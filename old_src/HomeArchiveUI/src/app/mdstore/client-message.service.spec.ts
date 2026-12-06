import { TestBed } from '@angular/core/testing';

import { ClientMessageService } from './client-message.service';

describe('ClientMessageService', () => {
  beforeEach(() => TestBed.configureTestingModule({}));

  it('should be created', () => {
    const service: ClientMessageService = TestBed.inject(ClientMessageService);
    expect(service).toBeTruthy();
  });
});
