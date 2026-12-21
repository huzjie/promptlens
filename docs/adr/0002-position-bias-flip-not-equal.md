# ADR-0002: 位置偏差的判据是"应该翻转"不是"相等"

## 状态
已采纳（修过一次）

## 背景
成对比较时 A/B 换位后重新问裁判。判断"有没有位置偏差"需要定义什么算一致。

## 决策
正序判 A（A 更好）→ 换位后真 A 在 B 位，一致时应判 B（"翻转"）。
判据：`reverse[i] == flip(forward[i])`。

## 踩坑
第一版写成 `reverse[i] == forward[i]` —— 这会让**恒定判 A 的弱裁判**
显示 0 偏差（因为它正序反序都判 A，看似"一致"）。语料 case
`position_biased_always_a` 当场抓到。

## 结果
`_OPPOSITE = {"A": "B", "B": "A", "TIE": "TIE"}`，不一致比例即 position_bias。
