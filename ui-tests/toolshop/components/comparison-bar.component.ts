import { BaseComponent } from '../../shared/base.component';

/** Bar that appears once products are selected for comparison. */
export class ComparisonBarComponent extends BaseComponent {
  readonly bar = this.page.getByTestId('comparison-bar');
  readonly compareNowLink = this.page.getByTestId('compare-link');
  readonly clearAllButton = this.bar.getByTestId('clear-comparison');

  async compareNow(): Promise<void> {
    await this.compareNowLink.click();
  }
}
