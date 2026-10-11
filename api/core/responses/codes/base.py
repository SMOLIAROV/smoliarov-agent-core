class BaseCode:
    _prefix: str = ""

    def __init_subclass__(cls, prefix: str | None = None, **kwargs):
        super().__init_subclass__(**kwargs)
        if prefix is not None:
            cls._prefix = prefix
        for name, value in list(vars(cls).items()):
            if name.isupper() and isinstance(value, str) and not name.startswith("_"):
                setattr(cls, name, f"{cls._prefix}.{value}" if cls._prefix else value)

    @classmethod
    def all(cls) -> list[str]:
        seen: list[str] = []
        for klass in reversed(cls.__mro__):
            for name, value in vars(klass).items():
                if name.isupper() and isinstance(value, str):
                    if value not in seen:
                        seen.append(value)
        return seen
