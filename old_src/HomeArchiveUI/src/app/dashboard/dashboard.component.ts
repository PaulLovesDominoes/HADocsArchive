import { Component, OnInit } from '@angular/core';
import { Router, NavigationStart, NavigationEnd } from '@angular/router';
import { filter, debounceTime } from 'rxjs/operators';

import { MdStoreService } from '../mdstore/md-store.service';
import { ClientMessageService } from '../mdstore/client-message.service';
import { MdStatus } from '../mdstore/md-store';

@Component({
  selector: 'app-dashboard',
  templateUrl: './dashboard.component.html',
  styleUrls: ['./dashboard.component.css']
})

export class DashboardComponent implements OnInit {
  mdStatus: MdStatus;

  constructor(
    public clientMessages: ClientMessageService, 
    private mdStore: MdStoreService
    ) { }

  ngOnInit() {
    // Disable CTRL-A
    document.onkeydown =
        function (objEvent) {
          if (objEvent.ctrlKey && objEvent.key === 'a')
            return false;
        };

    this.getStatus();
  }

  getStatus(): void {
    this.mdStore.getStatus().subscribe(value => this.mdStatus = value);
  }

  loaded(): boolean {
    return this.mdStatus !== undefined;
  }

  noError(): boolean {
    return !(this.mdStatus.md_error !== undefined && this.mdStatus.md_error != null);
  }
}
