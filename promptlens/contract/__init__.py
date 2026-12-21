"""contract —— 第 0 层契约包（无任何依赖）。

这里只放数据模型与纯函数: 不读文件、不联网、不写盘。
层号约定: contract(0) -> rubric(1) -> annotate(2) -> calibrate(3)
          -> report(4) -> web(5) / cli(6); evals 是旁路层。
"""

from .models import (  # noqa: F401
    Agreement,
    Annotation,
    CalibrationReport,
    Dimension,
    Item,
    JudgeVerdict,
    Rubric,
)
from .canonical import (  # noqa: F401
    canonical_json,
    digest,
    normalize_text,
)
from .errors import (  # noqa: F401
    CalibrationError,
    ConfigError,
    ContractError,
    RubricError,
)

__all__ = [
    "Agreement", "Annotation", "CalibrationReport", "Dimension", "Item",
    "JudgeVerdict", "Rubric",
    "canonical_json", "digest", "normalize_text",
    "CalibrationError", "ConfigError", "ContractError", "RubricError",
]
