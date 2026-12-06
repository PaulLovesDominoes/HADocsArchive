import { TestBed } from '@angular/core/testing';

import { MdHttpErrorHandlerService } from './md-http-error-handler.service';

describe('HttpErrorHandlerService', () => {
  let service: MdHttpErrorHandlerService;

  beforeEach(() => {
    TestBed.configureTestingModule({});
    service = TestBed.inject(MdHttpErrorHandlerService);
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });
});
