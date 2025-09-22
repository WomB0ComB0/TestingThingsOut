# Python 3.11+
from __future__ import annotations
from typing import Self, Iterable, Generic, TypeVar

T = TypeVar("T")

class Cloneable(Generic[T]):
    """A tiny mixin to show Self with a generic base."""
    def clone(self: Self) -> Self:
        # Default: shallow clone via __class__ (works for simple dataclasses/POJOs)
        return self.__class__(**self.__dict__)  # type: ignore[arg-type]


class Vec2(Cloneable["Vec2"]):
    __slots__ = ("x", "y")

    def __init__(self, x: float, y: float) -> None:
        self.x = float(x)
        self.y = float(y)

    # --- Instance methods returning Self (fluent API) ---
    def add(self: Self, dx: float, dy: float) -> Self:
        self.x += dx
        self.y += dy
        return self

    def scale(self: Self, k: float) -> Self:
        self.x *= k
        self.y *= k
        return self

    # --- Alternative constructors typed with type[Self] -> Self ---
    @classmethod
    def from_iterable(cls: type[Self], it: Iterable[float]) -> Self:
        x, y = it
        return cls(x, y)

    @classmethod
    def zero(cls: type[Self]) -> Self:
        return cls(0.0, 0.0)

    # --- “Pure” methods that don’t mutate can still return Self for subclass-precision ---
    def plus(self: Self, other: "Vec2") -> Self:
        return self.__class__(self.x + other.x, self.y + other.y)  # preserves subclass

    # --- Regular helpers can return concrete types when appropriate ---
    def as_tuple(self) -> tuple[float, float]:
        return (self.x, self.y)

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(x={self.x:.2f}, y={self.y:.2f})"


class Vec3(Vec2):
    __slots__ = ("z",)

    def __init__(self, x: float, y: float, z: float) -> None:
        super().__init__(x, y)
        self.z = float(z)

    # Override constructors with same precise typing
    @classmethod
    def from_iterable(cls: type[Self], it: Iterable[float]) -> Self:
        x, y, z = it
        return cls(x, y, z)

    @classmethod
    def zero(cls: type[Self]) -> Self:
        return cls(0.0, 0.0, 0.0)

    # Extend fluent API; Self keeps subclass type in chains
    def add3(self: Self, dx: float, dy: float, dz: float) -> Self:
        self.x += dx
        self.y += dy
        self.z += dz
        return self

    def plus(self: Self, other: "Vec3") -> Self:  # narrow to Vec3 for safety
        return self.__class__(self.x + other.x, self.y + other.y, self.z + other.z)

    def as_tuple(self) -> tuple[float, float, float]:  # refined return
        return (self.x, self.y, self.z)

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(x={self.x:.2f}, y={self.y:.2f}, z={self.z:.2f})"


# ---------- Usage examples (what a type checker will “see”) ----------

# Constructors return the most specific type:
v2 = Vec2.zero()                    # Vec2
v3 = Vec3.zero()                    # Vec3

# Classmethod with type[Self] preserves subclass precision:
v3b = Vec3.from_iterable([1, 2, 3]) # Vec3

# Fluent chains keep subclass type thanks to Self:
v3c = Vec3.zero().add3(1, 2, 3).scale(2).add(0.5, 0.5)  # still Vec3

# Pure method that constructs a new instance remains precise:
sum3 = v3.plus(v3b)                 # Vec3

# Mix-in clone() returns Self as well:
cloned = v3c.clone()                # Vec3

# Concrete helpers can return non-Self types:
t = sum3.as_tuple()                 # tuple[float, float, float]
print(v2, v3, v3b, v3c, sum3, t)
