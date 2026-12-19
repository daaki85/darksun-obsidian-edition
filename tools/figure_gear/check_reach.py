"""Check shoulder-to-grip distance on the newly drawn NPC joints."""

import math
from unittest.mock import patch

import actors


def reach(tag, direction, pose, three=False):
    distances = []

    def record(pen, shoulder, elbow, grip, *args):
        distances.append(math.dist(shoulder, grip))

    with patch.object(actors, "limb", record):
        actors.actor(tag, direction, pose, three=three)
    return distances


if __name__ == "__main__":
    for tag in sorted(actors.targets):
        for direction in range(3):
            guard = reach(tag, direction, 5)
            for pose in range(5):
                for three in (False, True) if pose == 3 else (False,):
                    values = reach(tag, direction, pose, three)
                    for distance, resting in zip(values, guard, strict=True):
                        assert distance <= 1.30 * resting, (
                            tag, direction, pose, distance, resting
                        )
    print("NPC reach checked in three directions across", len(actors.targets), "studies")
