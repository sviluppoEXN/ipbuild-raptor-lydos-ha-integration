"""Differenze tra i modelli Velis, indicizzati per wheType. Nessuna dipendenza da HA."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Model:
    path: str                       # "medPlantData", "sePlantData", ...
    modes: dict = field(default_factory=dict)  # valore API -> stato HA
    prefix: str | None = None       # prefisso impostazioni: Med, Se, Slp
    target: str | None = "reqTemp"  # None = temperatura non impostabile
    current: str = "temp"
    mode_key: str = "mode"
    eco: bool = False
    boost_switch: bool = False
    showers: bool = False
    binary: tuple = ("heatReq", "antiLeg")
    usages: str = "Dhw"

    @property
    def max_temp_key(self) -> str | None:
        return self.prefix and f"{self.prefix}MaxSetpointTemperature"

    @property
    def antileg_key(self) -> str | None:
        return self.prefix and f"{self.prefix}AntilegionellaOnOff"


_BASIC = {1: "manual", 5: "program"}
_BOOST = {**_BASIC, 9: "boost"}
_HEAT_PUMP = "DhwHeatingPumpElec,DhwResistorElec"


def _med(modes: dict) -> Model:
    return Model("medPlantData", modes, "Med", eco=True)


MODELS: dict[int, Model] = {
    1: Model("plantData", {**_BASIC, 8: "night"}, target=None, eco=True,
             showers=True, binary=("state",)),
    2: Model("sePlantData", {1: "imemory", 2: "green", 6: "program", 7: "boost"}, "Se",
             usages=_HEAT_PUMP),
    3: _med(_BOOST),
    # GREEN (0) si puo' solo leggere: per impostarlo serve il login web di Ariston
    4: Model("slpPlantData", {0: "green", 1: "comfort", 2: "fast", 3: "auto", 6: "green_plus"},
             "Slp", target="comfortTemp", current="waterTemp", mode_key="opMode",
             boost_switch=True, binary=(), usages=_HEAT_PUMP),
    5: _med(_BASIC),
    6: _med(_BASIC),
    7: _med(_BASIC),
    8: _med(_BOOST),
}
