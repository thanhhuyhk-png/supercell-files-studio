// Sổ đăng ký các tập phim: khi tạo tập mới ở studio/src/episodes/<slug>/, thêm 1 dòng import và 1 phần tử vào mảng EPISODES.
import { rewind } from './rewind';
import { copyPaste } from './copy-paste';
import { joplinEP001 } from './EP001-joplin-2011';

export const EPISODES = [rewind, copyPaste, joplinEP001];
