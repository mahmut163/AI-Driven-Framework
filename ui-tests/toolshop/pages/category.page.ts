import { BasePage } from '../../shared/base.page';
import { HeaderComponent } from '../components/header.component';

/** Product list of one category (/category/<slug>), reached from the Categories menu. */
export class CategoryPage extends BasePage {
  protected readonly path = '/category';

  readonly header = new HeaderComponent(this.page);

  readonly title = this.page.getByTestId('page-title');
  readonly productNames = this.page.getByTestId('product-name');
}
