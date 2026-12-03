"""Ejecutor alternativo que permite elegir algorithm1, algorithm2 o algorithm3."""
from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Tuple

from Agent.Agent3 import Agent
from Capture import Capture, DEFAULT_REGION
from Controll import Controll
from Perception import Perception, PerceptionError

log = logging.getLogger("DiamondRush")


@dataclass
class Config:
    time_limit: float = 120.0
    max_agent_errors: int = 5
    settle_delay: float = 0.15
    algorithm: int = 2  # Cambia a 1 o 2 para seleccionar otro algoritmo.
    region: Tuple[int, int, int, int] = DEFAULT_REGION


class Abort(Exception):
    """Detiene toda la ejecución."""


class Environment:
    def __init__(self, config: Config):
        if config.algorithm not in (1, 2, 3):
            raise ValueError("Config.algorithm debe ser 1, 2 o 3")
        self.cfg = config
        self.capture = Capture(config.region)
        self.perception = Perception()
        self.agent = Agent()
        self.controll = Controll()

        self.errors_in_level = 0
        self.deadline = 0.0
        self.initial_level = None
        self.algorithm = config.algorithm

    def run(self) -> int:
        try:
            log.info("Empezando: enfoca la ventana del juego.")
            log.info("Algoritmo seleccionado: %d", self.algorithm)
            self._start_global_timer()
            self.observe()
            self.initial_level = self.hud.level

            while True:
                self.check_time()
                result = self.agent.compute(self.board, self.algorithm)
                self.check_time()

                if not result.moves:
                    log.info("El algoritmo %d no propuso movimientos; se cambia al algoritmo 1.",
                             self.algorithm)
                    self.algorithm = 1
                    time.sleep(self.cfg.settle_delay)
                    self.observe()
                    continue

                log.info("Algoritmo %d: plan de %d movimientos%s", self.algorithm, len(result.moves),
                         " (final)" if result.is_final else "")
                self.execute(result.moves)
                self.check_time()

                if result.is_final:
                    time.sleep(self.cfg.settle_delay)
                    self.observe()
                    if self.hud.level == self.initial_level + 1:
                        elapsed = time.monotonic() - (self.deadline - self.cfg.time_limit)
                        log.info("Nivel %s completado en %.1f s.", self.initial_level, elapsed)
                        return 0
                    self._register_error("el plan final no completó el nivel")
                    self.algorithm = 1
                else:
                    self.observe()
        except Abort as stop:
            log.warning("Ejecución abortada: %s", stop)
            return 1
        except KeyboardInterrupt:
            log.warning("Interrumpido por el usuario")
            return 130

    def observe(self) -> None:
        try:
            observation = self.perception.parse(self.capture.grab())
            if observation.is_reliable:
                self.board = observation.board
                self.hud = observation.hud
                return
            reason = "observación no fiable (celdas desconocidas o HUD inconsistente)"
        except PerceptionError as exc:
            reason = str(exc)
        raise Abort(f"No se pudo leer el juego: {reason}")

    def execute(self, moves) -> None:
        for move in moves:
            self.check_time()
            self.controll.move(move)

    def _register_error(self, reason: str) -> None:
        self.errors_in_level += 1
        log.warning("Error %d/%d en el nivel: %s.", self.errors_in_level,
                    self.cfg.max_agent_errors, reason)
        if self.errors_in_level >= self.cfg.max_agent_errors:
            raise Abort("El agente fue incapaz de resolver el nivel")

    def _start_global_timer(self) -> None:
        self.deadline = time.monotonic() + self.cfg.time_limit

    def check_time(self) -> None:
        if time.monotonic() > self.deadline:
            raise Abort(f"Tiempo global agotado: más de {self.cfg.time_limit:.0f} s de ejecución.")


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    return Environment(Config()).run()


if __name__ == "__main__":
    raise SystemExit(main())
