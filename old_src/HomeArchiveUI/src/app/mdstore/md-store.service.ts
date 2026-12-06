import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';

import { Observable, of, pipe } from 'rxjs';
import {filter, map, catchError, share, tap} from 'rxjs/operators';

import { ClientMessageService } from './client-message.service';

import {MdStatus, MdObject, MdItem, MdFolder, MdOperation, MdExecuteStatus, MdUndoAction, MdItemOp, MdFolderItem} from './md-store';
import { MdHttpErrorHandlerService, MdHandleError } from './md-http-error-handler.service';
import {valueReferenceToExpression} from '@angular/compiler-cli/src/ngtsc/annotations/src/util';

export function makeOp(type:string, args:object = null):MdOperation {
  let newOp = new MdOperation();
  newOp.type = type;

  if(args != null) {
    for (const k in args) {
      if (args.hasOwnProperty(k))
        newOp[k] = args[k];
    }
  }

  return newOp;
}

export function id4URL(id:string):string {
  return id.replace(/#/g,'%23');
}

interface ItemCache {
  [index:string]: MdItem;
}

@Injectable({
  providedIn: 'root'
})

export class MdStoreService {
  itemCache: ItemCache = {};
  timestampCache = {};
  private mdHandleError: MdHandleError;

  host = 'localhost:5000';

  undo_stack: Array<MdUndoAction> = [];
  redo_stack: Array<MdUndoAction> = [];

  constructor(private http: HttpClient,
              mdHttpErrorHandler: MdHttpErrorHandlerService,
              private messageService: ClientMessageService) {
    this.mdHandleError = mdHttpErrorHandler.createHandleError('MD-Store-Service');
  }

  /** High level status on the entire MD Store **/

  getStatus(): Observable<MdStatus> {
    this.messageService.add('MDStoreService:  Get Status');
    return this.http.get<MdStatus>('http://' + this.host + '/api/status')
        .pipe(catchError(this.mdHandleError<MdStatus>('getOverallStatus')))
        .pipe(share());
  }


  /** Fetching Items **/

  getItem(itemId: string): Observable<MdItem> {
    if(this.itemCache[itemId])
      return of(this.itemCache[itemId]);

    this.messageService.add('MDStoreService:  Get Item' + itemId);
    let obs = (this.http.get<MdItem>('http://' + this.host + '/api/item/' + id4URL(itemId)))
        .pipe(catchError(this.mdHandleError<MdItem>('getItem')))
        .pipe<MdItem>(map(value => {
          if(value['type'] === 'container')
            return new MdFolder(value);
          else
            return new MdObject(value);
        }))
        .pipe(share());

    obs.subscribe(mdf => {
      if( !mdf.md_error )
        this.cacheItem(mdf);
    });
    
    return obs;
  }


  /** Managing the Item Cache **/

  cacheItem(item:MdItem) {
    if(!(item._id in this.itemCache))
        this.itemCache[item._id] = item;
  }

  getCacheTs(item_id:string, defTs:string):string {
    if(defTs === undefined || defTs === null || defTs.length === 0)
      defTs = 'not-in-cache';

    if(item_id in this.itemCache) {
      let ts = this.itemCache[item_id].timestamp;
      if(ts === undefined) return defTs;
      else return ts;
    }
    else if (item_id in this.timestampCache)
      return this.timestampCache[item_id];
    else
      return defTs;
  }


  /** Executing Operations **/

  execOperation(home_id:string, itemIds:Array<string>, size:string, op:MdOperation) {
    this.messageService.add('MDStoreService:  Execute Operation: ' + JSON.stringify(op));
    let obs = this.http.post<MdExecuteStatus>('http://' + this.host + '/api/operations/execute',
        {ids:itemIds, size:size, op:op})
        .pipe(catchError(this.mdHandleError<MdExecuteStatus>('executeStatus')))
        .pipe<MdExecuteStatus>(map(value => new MdExecuteStatus(value, home_id)))
        .pipe<MdExecuteStatus>(tap(value => { this.createUndo(home_id, itemIds, op, value, size); }))
        .pipe<MdExecuteStatus>(tap(value => { this.updateItemsWithOp(value, op); }))
        .pipe(share());

    return obs;
  }

  // ** Updating the cache **

  // * Update items in the cache according to an operator

  updateItemsWithOp(value:MdExecuteStatus, op:MdOperation) {
    if(value.hasError()) return;

    for(let mdTs of value.timestamps) {
      this.updateCacheItem(mdTs.item_id, mdTs.timestamp, op);
    }
  }

  // * Update items in the cache according to a list of operators for each item

  updateItemsWithOpList(value:MdExecuteStatus, item_ops:Array<MdItemOp>) {
    if(value.hasError()) return;

    for(let mdTs of value.timestamps)
      this.updateCacheItem(mdTs.item_id, mdTs.timestamp);

    for(let item_op of item_ops)
      this.updateCacheItem(item_op.item_id, null, null, item_op.operations);
  }

  // * Update an individual item in the cache

  updateCacheItem(item_id:string, ts:string = null, op:MdOperation = null, op_list:Array<MdOperation> = null) {
    if(item_id in this.itemCache) {
      let item = this.itemCache[item_id];

      if(ts != null)  item.timestamp = ts;

      if(item.type === 'object') {
        let object = <MdObject>item;

        if(op_list != null)
          object.operations = op_list;
        else if(op != null) {
          if(op.type === 'revert-all')
            object.operations = [];
          else if(op.type === 'revert')
            object.operations.pop();
          else {
            if(object.operations === undefined || object.operations == null)
              object.operations = [];
            object.operations.push(op);
          }
        }
      }
    }
    else if(ts != null)
      this.timestampCache[item_id] = ts;
  }


  /*** Undo and Redo ***/

  createUndo(home_id:string, affectedIds:Array<string>, op:MdOperation, execStatus: MdExecuteStatus, size:string) {
    let undo_action = new MdUndoAction();

    undo_action.home_id = home_id;
    undo_action.affected_ids = affectedIds;
    undo_action.op = op;
    undo_action.undo_data = execStatus.undo_data;
    undo_action.size = size;

    this.undo_stack.push(undo_action);
    this.redo_stack = [];
  }

  undo() {
     if(this.undo_stack.length <= 0)  return;

     let undo_action = this.undo_stack.pop();
     this.redo_stack.push(undo_action);

    this.messageService.add('MDStoreService:  UNDO Operation: ' + JSON.stringify(undo_action.op));
    let obs = this.http.post<MdExecuteStatus>('http://' + this.host + '/api/operations/undo',
        undo_action.undo_data)
        .pipe(catchError(this.mdHandleError<MdExecuteStatus>('executeStatus')))
        .pipe<MdExecuteStatus>(map(value => new MdExecuteStatus(value, undo_action.home_id)))
        .pipe<MdExecuteStatus>(tap(value => {
          if(undo_action.undo_data.type === 'op')
            this.updateItemsWithOp(value, undo_action.undo_data.compound_op.op);
          else if(undo_action.undo_data.type === 'set')
            this.updateItemsWithOpList(value, undo_action.undo_data.item_ops);
        }))
        .pipe(tap(value => {
          this.setSelections(undo_action.home_id, undo_action.affected_ids);
        }))
        .pipe(share());

    return obs;
  }

  redo() {
    if(this.redo_stack.length <= 0)  return;

    let redo_action = this.redo_stack.pop();
    this.undo_stack.push(redo_action);

    this.messageService.add('MDStoreService:  Execute Operation: ' + JSON.stringify(redo_action.size));
    let obs = this.http.post<MdExecuteStatus>('http://' + this.host + '/api/operations/execute',
        {ids:redo_action.affected_ids, size:redo_action.size, op:redo_action.op})
        .pipe(catchError(this.mdHandleError<MdExecuteStatus>('executeStatus')))
        .pipe<MdExecuteStatus>(map(value => new MdExecuteStatus(value, redo_action.home_id)))
        .pipe<MdExecuteStatus>(tap(value => { this.updateItemsWithOp(value, redo_action.op); }))
        .pipe(tap(value => {
          this.setSelections(redo_action.home_id, redo_action.affected_ids);
        }))
        .pipe(share());

    return obs;
  }

  has_undo() { return this.undo_stack.length > 0; }
  has_redo() { return this.redo_stack.length > 0; }

  describe_undo():string {
    let l = this.undo_stack.length;
    if(l === 0) return 'last operation';
    return this.describe_undo_action(this.undo_stack[l-1]);
  }

  describe_redo():string {
    let l = this.redo_stack.length;
    if(l === 0)  return 'last undone operation';
    return this.describe_undo_action(this.redo_stack[l-1]);
  }

  describe_undo_action(undo_action:MdUndoAction):string {
    let l = undo_action.affected_ids.length;
    return undo_action.op.type + ' on ' + l + (l === 1 ? ' image' : ' images');
  }

  setSelections(item_id:string, child_items:Array<string>) {
    let item = this.itemCache[item_id];
    if(item === undefined || item.type !== 'container') return;

    let folder = <MdFolder>item;
    let id_set = new Set<string>();

    for(let child_item of child_items)
      id_set.add(child_item);

    for(let sub_item of folder.children)
      sub_item.selected = id_set.has(sub_item._id);
  }
}
