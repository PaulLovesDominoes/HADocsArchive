/* tslint:disable:one-line */
import { Component, OnInit, AfterViewInit, AfterViewChecked, ChangeDetectorRef, HostListener, ViewChild, ElementRef} from '@angular/core';
import {Router, ActivatedRoute, NavigationStart, RouterEvent, NavigationEnd} from '@angular/router';
import { DatePipe, ViewportScroller } from '@angular/common';

import { MdStoreService, makeOp, id4URL } from '../mdstore/md-store.service';
import { ClientMessageService } from '../mdstore/client-message.service';
import { MatSliderChange } from '@angular/material/slider';

import {MdItem, MdObject, MdFolder, MdFolderItem, MdItemTimestamp, MdExecuteStatus, MdOperation} from '../mdstore/md-store';
import {filter, tap} from 'rxjs/operators';

const minImageSize = 100;
const maxImageSize = 500;
const minFontSize = 8;
const maxFontSize = 14;

@Component({
  selector: 'app-browse',
  templateUrl: './browse.component.html',
  styleUrls: ['./browse.component.css']
})
export class BrowseComponent implements OnInit, AfterViewInit, AfterViewChecked {
  static windowKeydownFunction: any = window.onkeydown;
  @ViewChild('scrollContent', { read: ElementRef }) public scrollContent: ElementRef<any>;

  id: string;
  md_item: MdItem;
  md_folder: MdFolder;
  md_object: MdObject;

  subItems: Array<MdFolderItem>;

  parentFolders: Array<string>;

  cardSizeSlider: number;
  cardSize: string;
  titleFontSize: string;

  activeOperation = false;
  folderSelectedCount = 0;
  imageSelectedCount = 0;
  selectedCount = 0;
  subItemCount = 0;
  // itemsToUpdate: Array<MdFolderItem>;

  // *** Handling selections
  oldClick: MdFolderItem;

  scrolled: boolean;

  host = 'localhost:5000';

  constructor(
    private router: Router,
    public route: ActivatedRoute,
    public clientMessages: ClientMessageService, 
    private mdStore: MdStoreService,
    private datePipe: DatePipe,
    private ref: ChangeDetectorRef,
    private viewportScroller: ViewportScroller
  ) { 
    this.cardSizeSlider = 50;
    this.updateCardSize();
    this.id = '';

    router.events.pipe(
        filter( (event: RouterEvent) =>( event instanceof NavigationEnd ) )
    ).subscribe( (event:NavigationEnd) => {
      this.disableCtrlA();
      console.log('NAVIGATION END - ' + new Date());
      this.scrolled = false;
    });
  }

  static keyHandler = function(objEvent) {
    if (objEvent.ctrlKey && (objEvent.key === 'a' || objEvent.key === 's'))
      return false;
    else if(BrowseComponent.windowKeydownFunction != null && typeof(BrowseComponent.windowKeydownFunction) === 'function')
      return BrowseComponent.windowKeydownFunction(objEvent);
  };

  ngOnInit() {
    this.disableCtrlA();
    this.scrolled = false;

    this.route.firstChild.url.subscribe( urls => {
      let testPath = '';
      const testPathSize: number = urls.length;
      for (let r = 0 ; r < urls.length ; r++) {
        if(r > 0)
          testPath = testPath + '/';
        testPath = testPath + decodeURI(urls[r].path);
      }
      this.loadItem(testPath);
    });
  }

  ngAfterViewInit() {
    console.log('View Init');
  }

  ngAfterViewChecked() {
    if(!this.scrolled && this.scrollContent !== undefined && this.md_folder != null && this.md_folder.position !== undefined) {
      this.scrollContent.nativeElement.scrollTop = this.md_folder.position;
      console.log("SCROLLED TO: " + this.md_folder.position);
      this.scrolled = true;
    }
  }

  @HostListener('document:keyup', ['$event'])
  handleKeyboardEvent(event: KeyboardEvent) {
    if(event.key === 'a' && event.ctrlKey )
      this.selectAll(true);
    else if(event.key === 'Escape' )
      this.selectAll(false);
    else if(event.key === 'z' && event.ctrlKey)
      this.undo();
    else if(event.key === 'y' && event.ctrlKey)
      this.redo();
  }

  disableCtrlA() {
    // Disable CTRL-A
    if(document.onkeydown !== BrowseComponent.keyHandler)
        BrowseComponent.windowKeydownFunction = document.onkeydown;

    document.onkeydown = BrowseComponent.keyHandler;
  }


  // ***
  // *** MANAGE RE-SIZING SLIDER
  // ***

  sizeSliderInput(change: MatSliderChange): void {
    if (change.value == null) {
      return;
    }
    this.setSizeSlider(change.value);
  }

  setSizeSlider(pct: number): void {
    this.cardSizeSlider = pct;
    this.updateCardSize();
  }

  updateCardSize() {
    this.cardSize = (minImageSize + (maxImageSize - minImageSize) * (this.cardSizeSlider / 100)) + 'px';

    if(this.cardSizeSlider > 50) {
      this.titleFontSize = maxFontSize + 'pt';
    } else {
      this.titleFontSize = (minFontSize + (maxFontSize - minFontSize) * (this.cardSizeSlider / 50)) + 'pt';
    }
  }


  // ***
  // *** ITEM MANAGEMENT
  // ***

  clickCard(itemId: string, event:MouseEvent): void {
    if((<HTMLDivElement>(event.target)).className.includes('mat-checkbox')) return;

    this.gotoItem(itemId);
  }

  gotoItem(itemId: string): void {
    if(this.md_folder != null) {
      this.md_folder.position = this.scrollContent.nativeElement.scrollTop;
      console.log('Clicked Scroll Position = ' + this.scrollContent.nativeElement.scrollTop);
    }

    this.loadItem(itemId);
    let id_components = itemId.split('/')
        .map(encodeURIComponent)
        .map(item => item.replace('(','%28').replace(')','%29'));
    let cleansed_id = id_components.join('/');
    let promise = this.router.navigateByUrl('/browse/' + cleansed_id);
    promise.then(value => {this.disableCtrlA();});
  }

  setItemId(itemId: string) {
    this.id = itemId;
    this.md_item = null;
    this.md_folder = null;
    this.md_object = null;
    this.subItems = null;
    this.parentFolders = itemId.split('/');
  }

  loadItem(itemId: string): void {
    if(itemId === this.id)
        return;
    this.setItemId(itemId);
    this.mdStore.getItem(itemId).subscribe(item => {
      this.md_item = item;
      this.id = itemId;
      if(this.hasError()) return;

      if(item != null)
        this.parentFolders = item._id.split('/');

      if(item == null) {
        this.md_folder = null;
        this.subItems = [];
        this.subItemCount = 0;
      }
      else if(this.md_item.type === 'container') {
        this.md_folder = <MdFolder>item;

        // Put the items on in order, folders first
        this.subItems = this.md_folder.children.filter(hit => hit.type === 'container');
        this.subItems = this.subItems.concat(this.md_folder.children.filter(hit => hit.type !== 'container'));

        this.subItemCount = this.subItems.length;

        this.selectedCount = 0;
        this.folderSelectedCount = 0;
        this.imageSelectedCount = 0;

        // Now, number them from 0 to N-1, so we can determine shift-click order
        let num = 0;
        this.subItems.forEach(i => {
          i.displayNum = num++;
          if(i.selected === undefined)
            i.selected = false;
          if(i.selected) {
            this.selectedCount++;
            if(i.type === 'container')
              this.folderSelectedCount++;
            else
              this.imageSelectedCount++;
          }
        });

      }
      else if(this.md_item.type === 'object') {
        this.md_object = <MdObject>item;
        this.subItemCount = 0;
      }

      this.disableCtrlA();
    });
  }

  loaded():boolean {
    return (this.md_item !== undefined) && this.md_item != null;
  }

  hasError():boolean {
    return this.loaded() && this.md_item.hasError();
  }

  getTs(itemId:string, defTs:string):string {
    return this.mdStore.getCacheTs(itemId, defTs);
  }

  getParentFolderId(parent_index: number): string {
      let folder_id = '';
      for(let i = 0; i <= parent_index; i++) {
        if (i === 0) {
          folder_id = this.parentFolders[i];
        } else {
          folder_id = folder_id + '/' + this.parentFolders[i];
        }
      }
      return folder_id;
  }

  numItems():number {
    if(this.subItems == null) return 1;
    else return this.subItems.length;
  }

  numOperations():number {
    if(this.md_object == null || this.md_object.operations == null) return 0;
    else return this.md_object.operations.length;
  }

  // ***
  // *** URL Management
  // ***

  getImageUrl(item_id: string): string {
    return this.makeImageUrl(item_id, 'sm');
  }

  getDownloadUrl(item_id: string): string {
    return this.makeImageUrl(item_id, 'lg');
  }

  makeImageUrl(item_id: string, size: string): string {
    return 'http://' + this.host + '/file/' + id4URL(item_id) + '/' + size;
  }

  toJson(md_item: MdItem) {
    return JSON.stringify(md_item);
  }


  // ***
  // *** Selection Controls
  // ***

  select(item:MdFolderItem, isShift:boolean) {
    if(!isShift) {
      this.oldClick = item;
    }
    else {
      let selectValue= this.oldClick.selected;
      let selectDir = 1;
      if(this.oldClick.displayNum > item.displayNum)
        selectDir = -1;

      for(let i = this.oldClick.displayNum ; i !== item.displayNum ; i +=  selectDir) {
        let oldVal = this.subItems[i].selected;
        if(oldVal !== selectValue)
          this.updateSelectedCounts(this.subItems[i], selectValue ? 1 : -1);
        this.subItems[i].selected = selectValue;
      }
    }
  }

  selectAll(which:boolean) {
    this.folderSelectedCount = 0;
    this.imageSelectedCount = 0;
    this.selectedCount = 0;
    for(let item of this.subItems) {
      item.selected = which;
      if(which)  this.updateSelectedCounts(item, 1);
    }
  }

  numSelected():number {
    if(this.subItems == null) return 0;

    let count = 0;
    for(let subItem of this.subItems) {
      if(subItem.selected)
        count++;
    }

    return count;
  }

  updateSelectedCounts(item, value) {
    this.selectedCount += value;
    if(item.type === 'container')
      this.folderSelectedCount += value;
    else
      this.imageSelectedCount += value;
  }

  myModelChanged(item:MdFolderItem) {
    this.updateSelectedCounts(item, item.selected ? 1 : -1);  // item.selected is the new value, after it was changed
  }

  // ***
  // *** Executing Operations
  // ***

  execOp(type:string, args:object = null) {
    this.execMdOp(makeOp(type, args));
  }

  execMdOp(op:MdOperation): void {
    if(this.activeOperation) return;

    let itemIds:Array<string> = [];

    if(this.subItems == null)
      itemIds = [this.id];
    else {
      for(let subItem of this.subItems) {
        if(subItem.selected) {
          itemIds.push(subItem._id);
        }
      }
    }

    this.mdStore.execOperation(this.md_item._id, itemIds, (this.subItems != null ? 'sm' : 'lg'), op)
        .subscribe();
  }

  describeOpArgs(op):string {
    let s = '';
    for(let k of Object.keys(op)) {
      if(k === 'type') continue;
      if(s.length > 0) s+= '\n';

      if(k === 'timestamp') {
        let d = new Date(op['timestamp']);
        s += this.datePipe.transform(d, 'LLL d, yyyy h:mm a');
      }
      else
        s += k + ': ' + op[k];
    }

    return s;
  }

  undo() {
    if(this.activeOperation || !this.has_undo()) return;
    this.mdStore.undo()
        .subscribe(value => {
          if(value.home_item !== this.id) this.gotoItem(value.home_item);
        });
  }

  redo() {
    if(this.activeOperation || !this.has_redo()) return;
    this.mdStore.redo()
        .subscribe(value => {
          if(value.home_item !== this.id) this.gotoItem(value.home_item);
        });
  }

  has_undo() { return this.mdStore.has_undo(); }
  has_redo() { return this.mdStore.has_redo(); }
  undo_text() { return this.mdStore.describe_undo(); }
  redo_text() { return this.mdStore.describe_redo(); }

}
