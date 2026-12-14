// 实测探针模板：把核心函数编译出来，喂真实数据跑，拿到硬数字。
// 用途：DEBUG 阶段第 2 步——在"猜"之前先"量"。
//
// 用法（在项目根目录执行，路径换成你自己的）：
//   cp <本文件> <项目>/_probe.ts
//   # 编辑下面的 import 和 roots/调用
//   ./node_modules/.bin/esbuild _probe.ts --bundle --platform=node --format=esm \
//       --outfile=_probe.mjs --log-level=error && node _probe.mjs
//   rm -f _probe.ts _probe.mjs
//
// 关键：脚本必须放在项目目录里编译（相对 import 才对），不要放 /tmp。

import { scanAudioFiles } from './electron/fs/scan';   // ← 换成你要实测的核心函数
import { normalizeAbsPath, normalizeUnicode } from './electron/fs/path';

// ★ 换成用户的真实路径，原样抄，不要简化
const roots = [
  'D:\\音乐素材库',
  'D:\\音乐素材库\\09部分',
];

for (const root of roots) {
  const actual = normalizeUnicode(root).trim().replace(/\\/g, '/').replace(/\/+$/, '');
  try {
    const outcome = await scanAudioFiles({ root: actual });
    console.log(JSON.stringify({
      root,
      count: outcome.files.length,
      first3: outcome.files.slice(0, 3).map((f: { relPath: string }) => f.relPath),
    }));
  } catch (e) {
    console.log(JSON.stringify({ root, error: String(e) }));
  }
}

// 读结果时的纪律：
// - 数字说明"链路通不通"：扫描能出数 → 排除扫描/格式，问题在更上游或更下游。
// - 数字为 0 或抛错 → 问题就在被测函数这一层，继续往下拆。
// - 每得到一行数字，就在排查笔记里记一句"排除了 X"。
