"""Agitateur seul (tâche 46) : le fichier FluidNC reste cohérent avec celui de la machine, et les
macros ne contiennent que du G-code attendu, avec les chiffres du Pi."""

import math
import re

import yaml

from .conftest import DOSSIER_PI

DEPOT = DOSSIER_PI.parent
SEUL = DEPOT / "fluidnc" / "agitateur_seul.yaml"
MACHINE_FLUIDNC = DEPOT / "fluidnc" / "mycelium_lavage.yaml"
DOSSIER_MACROS = DEPOT / "fluidnc" / "agitateur_seul"
MACROS = [
    "serrer",
    "ouvrir",
    "casser_fort",
    "doux",
    "arret_haut",
    "marquer_haut",
    "retourner",
    "redresser",
]

seul = yaml.safe_load(SEUL.read_text(encoding="utf-8"))
machine_fluidnc = yaml.safe_load(MACHINE_FLUIDNC.read_text(encoding="utf-8"))
machine = yaml.safe_load((DOSSIER_PI / "reglages" / "machine.yaml").read_text(encoding="utf-8"))
fluidnc_pi = yaml.safe_load((DOSSIER_PI / "reglages" / "fluidnc.yaml").read_text(encoding="utf-8"))
SORTIES = fluidnc_pi["cartes"]["mycelium_lavage"]["sorties"]

# Lignes permises dans une macro (rien d'autre : pas de réglage, pas de redémarrage).
LIGNE_PERMISE = re.compile(
    r"^(G21|G90|G91|\$HY|G92 A0|G1 A-?[0-9.]+ F[0-9.]+|G38\.3 Y-[0-9.]+ F[0-9.]+"
    r"|G4 P[0-9.]+|M6[45] P[0-9])$"
)


def lignes(nom: str) -> list[str]:
    texte = (DOSSIER_MACROS / f"{nom}.nc").read_text(encoding="utf-8")
    assert texte.isascii(), f"{nom}.nc : que des caractères simples (FluidNC lit des octets)"
    return [
        ligne.strip()
        for ligne in texte.splitlines()
        if ligne.strip() and not ligne.strip().startswith(";")
    ]


# ---------------------------------------------------------------- le fichier de réglages


def test_reste_un_exemple_sans_secret():
    texte = SEUL.read_text(encoding="utf-8")
    assert "EXEMPLE" in texte  # jamais envoyé à une carte tant que le mot reste
    assert not re.search(r"(?i)pass(word)?\s*:", texte)
    assert "ssid" not in texte.lower()


def test_memes_axes_et_pilotes_que_la_machine():
    assert set(seul["axes"]) == {"shared_stepper_disable_pin", "y", "a"}
    for axe in ("y", "a"):
        assert seul["axes"][axe] == machine_fluidnc["axes"][axe], f"axe {axe}"
    for cle in ("stepping", "start", "uart1", "probe"):
        assert seul[cle] == machine_fluidnc[cle], cle
    assert seul["axes"]["shared_stepper_disable_pin"] == "NO_PIN"


def test_memes_broches_pour_le_demi_tour_et_les_entrees():
    assert seul["user_outputs"] == {
        cle: machine_fluidnc["user_outputs"][cle]
        for cle in ("digital0_pin", "digital1_pin", "digital6_pin")
    }
    assert seul["control"] == {
        cle: machine_fluidnc["control"][cle] for cle in ("macro0_pin", "macro1_pin")
    }


def test_rien_de_la_lavage_ni_du_ruban():
    texte = yaml.dump(seul)
    for mot in ("digital2", "digital3", "digital4", "digital5", "digital7", "macro2", "gpio.12"):
        assert mot not in texte


# ---------------------------------------------------------------- les macros


def test_les_macros_existent_et_n_ont_que_du_gcode_attendu():
    assert sorted(p.stem for p in DOSSIER_MACROS.glob("*.nc")) == sorted(MACROS)
    for nom in MACROS:
        corps = lignes(nom)
        assert corps, nom
        for ligne in corps:
            assert LIGNE_PERMISE.match(ligne), f"{nom}.nc : ligne non prévue « {ligne} »"


def test_serrer_comme_le_pi():
    mors = machine["axes"]["mors"]
    course = (mors["course"][1] - mors["course"][0]) * 1000
    f = 2 * machine["porte_bocal"]["palpage_m_s"] * 60 * 1000
    assert lignes("serrer") == ["G21", "$HY", "G91", f"G38.3 Y-{course:.0f} F{f:.0f}", "G90"]
    # La course et l'axe sont ceux de FluidNC.
    assert seul["axes"]["y"]["max_travel_mm"] == round(course)
    assert lignes("ouvrir") == ["G21", "$HY"]


def test_regimes_de_la_manivelle_ceux_du_pi():
    v = machine["mycelium"]["vitesses"]
    assert max(v.values()) <= machine["mycelium"]["manivelle"]["max_tr_min"]
    tours = math.ceil(v["casse_tr_min"] * machine["mycelium"]["dose"]["casse_du_bloc_s"] / 60)
    assert lignes("casser_fort") == [
        "G21",
        "G91",
        f"G1 A{tours * 360} F{v['casse_tr_min'] * 360}",
        "G90",
        "G92 A0",
    ]
    mouvement = [ligne for ligne in lignes("doux") if ligne.startswith("G1 ")]
    assert len(mouvement) == 1
    angle, f = re.fullmatch(r"G1 A(\d+) F(\d+)", mouvement[0]).groups()
    assert int(f) == v["agitation_tr_min"] * 360
    assert int(angle) % 360 == 0  # tours entiers : retour au même angle
    assert lignes("arret_haut") == ["G21", "G90", f"G1 A0 F{v['placement_tr_min'] * 360}"]
    assert lignes("marquer_haut") == ["G21", "G90", "G92 A0"]
    # Les vitesses restent dans ce que la manivelle de FluidNC accepte.
    for nom in ("casser_fort", "doux", "arret_haut"):
        for ligne in lignes(nom):
            if m := re.search(r" F([0-9.]+)", ligne):
                assert float(m[1]) <= seul["axes"]["a"]["max_rate_mm_per_min"]


def test_demi_tour_jamais_les_deux_sens_et_tout_eteint_a_la_fin():
    aimant = SORTIES["electroaimant_verrou_plateau"]
    bas, debout = SORTIES["demi_tour_vers_tete_en_bas"], SORTIES["demi_tour_vers_debout"]
    # Les sorties de FluidNC du fichier seul sont bien celles-là.
    assert {f"digital{n}_pin" for n in (bas, debout, aimant)} == set(seul["user_outputs"])
    relache = machine["porte_bocal"]["demi_tour"]["relache_s"]
    for nom, voulu, autre in (("retourner", bas, debout), ("redresser", debout, bas)):
        corps = lignes(nom)
        assert corps == [
            f"M65 P{autre}",
            f"M64 P{aimant}",
            f"M64 P{voulu}",
            f"G4 P{relache}",
            f"M65 P{aimant}",
            "G4 P1.8",
            f"M65 P{voulu}",
        ]
        # Le moteur s'arrête en moins que le délai maximal du Pi.
        attentes = sum(
            float(m[1]) for ligne in corps if (m := re.fullmatch(r"G4 P([0-9.]+)", ligne))
        )
        assert attentes <= machine["porte_bocal"]["demi_tour"]["delai_max_s"]
