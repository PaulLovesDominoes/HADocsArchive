import { Injectable } from '@angular/core';

import { HttpErrorResponse } from '@angular/common/http';

import { Observable, of } from 'rxjs';

import { ClientMessageService } from './client-message.service';
import {MdError, MdErrorResponse} from './md-store';

/** Type of the handleError function returned by HttpErrorHandler.createHandleError */
export type MdHandleError =
     <T extends MdErrorResponse>(operation?: string, result?: T) => (error: HttpErrorResponse) => Observable<T>;

@Injectable({providedIn: 'root'})
export class MdHttpErrorHandlerService {
  constructor(private messageService: ClientMessageService) { }

  /** Create curried handleError function that already knows the service name */
  createHandleError = (serviceName = '') => <T extends MdErrorResponse>
      (operation = 'operation', result = {} as T) => this.handleError(serviceName, operation, result)

  /**
   * Returns a function that handles Http operation failures.
   * This error handler lets the app continue to run as if no error occurred.
   * @param serviceName = name of the data service that attempted the operation
   * @param operation - name of the operation that failed
   */
  handleError<T extends MdErrorResponse> (serviceName = '', operation = 'operation', result = {} as T) {

    return (error: HttpErrorResponse): Observable<T> => {
      // TODO: send the error to remote logging infrastructure
      const message = (error.error instanceof ErrorEvent) ?
          error.error.message :
          error.message;

      console.error(message); // log to console instead

      // TODO: better job of transforming error for user consumption
      this.messageService.add(`${serviceName}: ${operation} failed: ${message} body: ${error.error}`);

      let mdError = new MdError();
      mdError.message = message;
      mdError.status = error.status;
      mdError.status_text = error.statusText;

      result.md_error = mdError;

      // Let the app keep running by returning a safe result.
      return of(result);
    };

  }
}
