# ADR-0009: doctor 的 stream 在调用时解析

## 状态
已采纳（修过一次）

## 背景
`def run_doctor(stream=sys.stdout)` 的默认参数在 **import 时**就绑定了
当时的 sys.stdout。之后 `redirect_stdout(buf)` 换流的捕获全部落空 ——
测试里表现为 doctor 输出为空。

## 决策
`stream=None`，函数体内 `out = stream if stream is not None else sys.stdout`。

## 教训
默认参数是求值一次的；涉及 IO 对象时一律延迟到调用时解析。
