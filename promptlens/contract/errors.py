"""错误类型（第 0 层）。"""


class ContractError(Exception):
    """契约层错误（数据模型不合法）。"""


class ConfigError(ContractError):
    """配置/策略文件错误。"""


class RubricError(ContractError):
    """评分表定义错误。"""


class CalibrationError(ContractError):
    """校准计算错误。"""
