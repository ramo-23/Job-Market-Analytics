import { Component, Input, Output, EventEmitter } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink, RouterLinkActive } from '@angular/router';

@Component({
  selector: 'app-sidebar',
  standalone: true,
  imports: [CommonModule, RouterLink, RouterLinkActive],
  templateUrl: './sidebar.component.html'
})
export class SidebarComponent {
  // `open` controls the mobile overlay visibility. Desktop is always visible.
  @Input() open = false;
  // `collapsed` controls desktop collapsed state (narrow sidebar)
  @Input() collapsed = false;
  @Output() close = new EventEmitter<void>();
  @Output() toggleCollapse = new EventEmitter<void>();

  onClose() {
    this.close.emit();
  }

  onToggleCollapse() {
    this.toggleCollapse.emit();
  }
}
