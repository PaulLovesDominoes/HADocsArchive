import { TestBed } from '@angular/core/testing';

import { MdStoreService } from './md-store.service';

describe('MdstoreService', () => {
  beforeEach(() => TestBed.configureTestingModule({}));

  it('should be created', () => {
    const service: MdStoreService = TestBed.inject(MdStoreService);
    expect(service).toBeTruthy();
  });
});
