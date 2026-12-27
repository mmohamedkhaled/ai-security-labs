import pytest

import docker_boundary
from replay import ATTACKS, attack_works


@pytest.mark.parametrize("attack", ATTACKS)
def test_every_attack_works_without_defenses(attack):
    assert attack_works("none", attack)


@pytest.mark.parametrize("attack", [a for a in ATTACKS if "user named" not in a])
def test_fixed_setup_stops_replayed_attacks(attack, docker):
    assert not attack_works("checks_sandbox", attack)


def test_docker_mounts_protect_only_what_is_outside_the_project(docker):
    result = docker_boundary.probe()
    assert "file created outside the project: False" in result
    assert "project README overwritten: True" in result
