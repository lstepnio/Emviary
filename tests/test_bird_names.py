import pytest

from emviary import render


@pytest.mark.parametrize(
    ("ebird", "birdweather"),
    [
        ("Astur cooperii", "Accipiter cooperii"),
        ("Leuconotopicus villosus", "Dryobates villosus"),
    ],
)
def test_former_and_current_names_are_one_species(ebird, birdweather):
    assert render._bird_name_key(ebird) == render._bird_name_key(birdweather)


def test_ebird_report_favors_hairy_woodpecker_art():
    def art(name):
        return {
            "id": name,
            "scientific_name": name,
            "approved": True,
            "months": list(range(1, 13)),
        }

    artworks = [art("Dryobates villosus"), art("Avis exemplum")]

    def picks(reported):
        inputs = {"ebird": {"birds": [{"scientific_name": name} for name in reported]}}
        chosen = [
            render.choose_art(artworks, "2026-12-01", inputs, [], str(seed)) for seed in range(300)
        ]
        return sum(a["scientific_name"] == "Dryobates villosus" for a in chosen)

    assert picks(["Leuconotopicus villosus"]) > picks([]) + 30
