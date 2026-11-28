// Sổ đăng ký các tập phim: khi tạo tập mới ở studio/src/episodes/<slug>/, thêm 1 dòng import và 1 phần tử vào mảng EPISODES.
import { rewind } from './rewind';
import { copyPaste } from './copy-paste';
import { joplinEP001 } from './EP001-joplin-2011';
import { mooreEP002 } from './EP002-moore-2013';

export const EPISODES = [rewind, copyPaste, joplinEP001, mooreEP002];
