#!/bin/bash
SRC="C:/Users/xiaoy/xwechat_files/wxid_7vkb5kywuj6922_91b5/msg/file/2026-12"
DST="C:/Users/xiaoy/Desktop/2026年工作匠兮心/2026年融资"

# 用 find 按通配符精确定位源文件（规避特殊字符），复制到目标项目文件夹
# 复制所有命中文件（原件 + (1) 副本都要）；重复调用为幂等覆盖，无副作用
copy_match() {
  local pattern="$1" dest="$2"
  local found=0 f
  while IFS= read -r -d '' f; do
    found=1
    mkdir -p "$DST/$dest"
    cp -f "$f" "$DST/$dest/" && echo "OK  $(basename "$f")  ->  $dest"
  done < <(find "$SRC" -maxdepth 1 -type f -name "$pattern" -print0)
  if [ "$found" -eq 0 ]; then echo "MISS [$pattern]"; return 1; fi
}

# 南京森思
copy_match "*高危工业空间*" "南京森思融资"
copy_match "*封闭空间飞行机器人*" "南京森思融资"
copy_match "南京森思_融资资料要点提炼.md" "南京森思融资"
copy_match "南京森思_融资资料要点提炼(1).md" "南京森思融资"
# 暖科技 / 万里无云
copy_match "*暖科技*" "暖科技融资"
copy_match "*万里无云*" "万里无云融资"
# 闪渡
copy_match "*闪渡*" "闪渡科技融资"
# 仁会生物
copy_match "*仁会生物*" "仁会生物融资"
# TOBio 澳斯康
copy_match "*TOBio*" "TOBio澳斯康生物融资"
# CCT AI
copy_match "*企业AI Agent*" "CCT-AI融资"
# 华迈医疗
copy_match "*华迈医疗*" "华迈医疗融资"
# 锦脑医疗
copy_match "*锦脑医疗*" "锦脑医疗融资"
# 东方积木（两份）
copy_match "*东方积木*(1).pdf" "东方积木融资"
copy_match "*东方积木*" "东方积木融资"
# 优米泰（融资计划书+高管简介，各两份）
copy_match "*优米泰融资计划书*(1).pdf" "优米泰融资"
copy_match "*优米泰融资计划书*" "优米泰融资"
copy_match "*优米泰核心高管简介*(1).pdf" "优米泰融资"
copy_match "*优米泰核心高管简介*" "优米泰融资"
# 赞南（两份）
copy_match "*赞南简介*(1).pdf" "赞南科技融资"
copy_match "*赞南简介*" "赞南科技融资"
# 菲瑞药业
copy_match "*菲瑞药业商业计划书*" "菲瑞药业融资"
# 昌进生物
copy_match "*昌进介绍*" "昌进生物融资"
# 立妙达
copy_match "*立妙达*" "立妙达融资"
# 深兰科技（5份）
copy_match "*深兰BP*" "深兰科技融资"
copy_match "*长三角总部*" "深兰科技融资"
copy_match "*机器人制造工厂*" "深兰科技融资"
copy_match "*创始人简介*" "深兰科技融资"
copy_match "*集团简介*" "深兰科技融资"
# 存储芯片
copy_match "*存储芯片*" "存储芯片项目融资"
# 招商项目（4个）
copy_match "*五轴数控*" "五轴数控系统项目融资"
copy_match "*航空数字化装备*" "航空数字化装备项目融资"
copy_match "*精密传感器*" "精密传感器项目融资"
copy_match "*通信芯片*" "通信芯片及器件项目融资"
