"""Điểm vào của extension `lawext` ở mỗi khách: bật tính năng theo `<QUILLO_EXTENSIONS_PATH>/lawext.toml`.

Cấu hình đọc một lần lúc api khởi động. Sai cấu hình thì ném lỗi (api không lên) thay vì bỏ qua: một tính năng gõ sai tên
mà lặng lẽ tắt là lỗi chỉ phát hiện khi khách gọi điện."""

import logging
import tomllib
from pathlib import Path

from fastapi import Depends, HTTPException

from lawext.features import FEATURES

log = logging.getLogger("lawext")
CONFIG = "lawext.toml"
TOP_KEYS = {"customer", "features"}
FEATURE_KEYS = {"enabled", "groups"}


class ConfigError(ValueError):
    pass


def load(path: Path) -> dict | None:
    if not path.is_file():
        return None
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as error:
        raise ConfigError(f"{CONFIG}: không đọc được TOML ({error})") from error
    unknown = sorted(set(data) - TOP_KEYS)
    if unknown:
        raise ConfigError(f"{CONFIG}: khoá không biết ở cấp gốc: {', '.join(unknown)} (chỉ có {', '.join(sorted(TOP_KEYS))})")
    customer = data.get("customer")
    if not isinstance(customer, str) or not customer.strip():
        raise ConfigError(f"{CONFIG}: thiếu customer (tên khách, chuỗi)")
    features = data.get("features", {})
    if not isinstance(features, dict):
        raise ConfigError(f"{CONFIG}: features phải là bảng [features.<tên>]")
    flags = {}
    for name, table in features.items():
        if name not in FEATURES:
            raise ConfigError(f"{CONFIG}: tính năng không có: {name} (chỉ có {', '.join(FEATURES)})")
        if not isinstance(table, dict):
            raise ConfigError(f"{CONFIG}: features.{name} phải là bảng")
        extra = sorted(set(table) - FEATURE_KEYS)
        if extra:
            raise ConfigError(f"{CONFIG}: features.{name} có khoá không biết: {', '.join(extra)}")
        if not isinstance(table.get("enabled"), bool):
            raise ConfigError(f"{CONFIG}: features.{name}.enabled phải là true/false")
        groups = table.get("groups")
        if groups is not None and (not isinstance(groups, list)
                                   or not all(isinstance(g, str) and g.strip() for g in groups)):
            raise ConfigError(f"{CONFIG}: features.{name}.groups phải là danh sách tên nhóm (chuỗi)")
        flags[name] = (table["enabled"], None if groups is None else frozenset(groups))
    return {"customer": customer, "flags": flags}


def gate(ctx, groups: frozenset[str]):
    def allowed(user=Depends(ctx.require_user)):
        if not user.admin and not groups & user.groups:
            raise HTTPException(status_code=404, detail="Not Found")
        return user

    return allowed


def register(app, ctx):
    config = load(Path(ctx.settings.extensions_path) / CONFIG)
    if config is None:
        log.warning(f"không có {CONFIG}: mọi tính năng lawext tắt")
        return
    enabled = []
    for name, (on, groups) in config["flags"].items():
        if not on:
            continue
        dependencies = [] if groups is None else [Depends(gate(ctx, groups))]
        app.include_router(FEATURES[name](ctx), dependencies=dependencies)
        enabled.append(name)
    log.info(f"lawext cho khách {config['customer']}: bật {', '.join(enabled) or 'không tính năng nào'}")
