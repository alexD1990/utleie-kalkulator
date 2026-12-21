"""Regelverk og kilder for utleiere og leietakere (norske forhold).

Kildene er hentet fra Huseiernes Landsforbund (huseierne.no), Leieboerforeningen,
Forbrukerrådet, Husleietvistutvalget, Husbanken, Skatteetaten og Lovdata.
Innholdet er oppsummert for bruk i kalkulatoren – alltid sjekk originalkilden
og lovdata for fullstendige og oppdaterte regler.
"""

from __future__ import annotations

KILDER = {
    "huseierne": "Huseierne",
    "leieboerforeningen": "Leieboerforeningen",
    "forbrukerradet": "Forbrukerrådet",
    "htu": "Husleietvistutvalget",
    "husbanken": "Husbanken",
    "skatteetaten": "Skatteetaten",
    "lovdata": "Lovdata",
    "ssb": "SSB",
}

# Hver ressurs: tittel, kort forklaring, url, kilde, og hvem den passer for.
RESSURSER = [
    # ---------------- Utleier ----------------
    {
        "rolle": "utleier",
        "tittel": "Husleieloven – 11 viktige regler som utleier",
        "tekst": "Lovens viktigste punkter for deg som leier ut: tilstand, depositum, husleie, vedlikehold, tilsyn og oppsigelse.",
        "url": "https://www.huseierne.no/alt-om-bolig/utleie/husleieloven-viktige-regler-du-ma-kjenne-til-som-utleier/",
        "kilde": "huseierne",
    },
    {
        "rolle": "utleier",
        "tittel": "Husleie og depositum",
        "tekst": "Hvordan husleien fastsettes, hvilke tillegg som er lov (strøm, brensel, målt vann/avløp) og reglene for depositumskonto og garanti.",
        "url": "https://www.huseierne.no/alt-om-bolig/utleie/for-utleie/husleie-og-depositum",
        "kilde": "huseierne",
    },
    {
        "rolle": "utleier",
        "tittel": "Regulering av husleien",
        "tekst": "KPI-indeksering etter 12 måneder med én måneds varsel, og gjengs leie etter 2 år og 6 måneder med seks måneders varsel.",
        "url": "https://www.huseierne.no/alt-om-bolig/leie-ut-bolig/under-utleie/regulering-av-leien/",
        "kilde": "huseierne",
    },
    {
        "rolle": "utleier",
        "tittel": "Oppsigelse av husleieavtale",
        "tekst": "Utleier må ha saklig grunn, si opp skriftlig og begrunnet, og opplyse om leierens protestrett. Tre måneders frist til utløpet av kalendermåneden.",
        "url": "https://www.huseierne.no/alt-om-bolig/utleie/avslutte-leieforholdet/oppsigelse-av-husleieavtale/",
        "kilde": "huseierne",
    },
    {
        "rolle": "utleier",
        "tittel": "Vedlikehold av leieobjekt",
        "tekst": "Utleier har hovedansvaret for vedlikeholdet. Leier svarer for blant annet låser, kraner, kontakter, brytere og inventar.",
        "url": "https://huseierne.no/alt-om-bolig/utleie/under-leieforholdet/vedlikehold-av-leieobjekt",
        "kilde": "huseierne",
    },
    {
        "rolle": "utleier",
        "tittel": "Utleiers adgang til leieobjektet",
        "tekst": "Leier har eksklusiv bruksrett. Utleier kan kreve adgang ved vanlig tilsyn, pliktig vedlikehold eller fare for skade (§ 5-6).",
        "url": "https://huseierne.no/alt-om-bolig/utleie/under-leieforholdet/utleiers-adgang-til-leieobjektet",
        "kilde": "huseierne",
    },
    {
        "rolle": "utleier",
        "tittel": "Leiekontrakt for bolig",
        "tekst": "Huseiernes digitale standardkontrakt for utleie av bolig.",
        "url": "https://www.huseierne.no/kontrakter/husleiekontrakt/",
        "kilde": "huseierne",
    },
    {
        "rolle": "utleier",
        "tittel": "Utleieforsikring",
        "tekst": "Hva utleieforsikringen dekker utover depositumet – skader, tapt leieinntekt og ansvar.",
        "url": "https://www.huseierne.no/alt-om-bolig/utleie/for-utleie/utleieforsikring",
        "kilde": "huseierne",
    },
    {
        "rolle": "utleier",
        "tittel": "Skattefri utleie av egen bolig",
        "tekst": "Skattefritt når du bruker minst halvparten av boligen selv (utleieverdi), ved inntil 20 000 kr i året, eller ved korttidsutleie inntil 15 000 kr. Sekundærbolig skattes med 22 %.",
        "url": "https://huseierne.no/alt-om-bolig/skatt-og-avgift/skatt-ved-utleie/skattefri-utleie-av-egen-bolig",
        "kilde": "huseierne",
    },
    {
        "rolle": "utleier",
        "tittel": "Skatt når du leier ut bolig og eiendom",
        "tekst": "Skatteetatens offisielle veiledning for leieinntekter, fradrag og rapportering.",
        "url": "https://www.skatteetaten.no/person/skatt/hjelp-til-riktig-skatt/bolig-og-eiendeler/bolig-eiendom-tomt/utleie",
        "kilde": "skatteetaten",
    },
    {
        "rolle": "utleier",
        "tittel": "SSBs husleiekalkulator",
        "tekst": "Regn ut lovlig KPI-regulering av husleien med Statistisk sentralbyrås kalkulator.",
        "url": "https://www.ssb.no/kalkulatorer/husleiekalkulator",
        "kilde": "ssb",
    },
    # ---------------- Leietaker ----------------
    {
        "rolle": "leietaker",
        "tittel": "Rettigheter for leieboere",
        "tekst": "Leieboerforeningens samlede oversikt over rettigheter og plikter i leieforholdet.",
        "url": "https://leieboerforeningen.no/rettigheter",
        "kilde": "leieboerforeningen",
    },
    {
        "rolle": "leietaker",
        "tittel": "Husleieloven i et nøtteskall",
        "tekst": "Leie, KPI og gjengs leie, depositum (maks seks måneders leie), oppsigelse og utkastelse forklart enkelt.",
        "url": "https://leieboerforeningen.no/rettigheter/husleieloven-i-et-notteskall",
        "kilde": "leieboerforeningen",
    },
    {
        "rolle": "leietaker",
        "tittel": "Sjekkliste før du leier bolig",
        "tekst": "Hva kontrakten bør inneholde, depositumskonto i ditt navn, og regler for kollektiv.",
        "url": "https://www.forbrukerradet.no/forside/bolig/husleie/sjekkliste-husleie/",
        "kilde": "forbrukerradet",
    },
    {
        "rolle": "leietaker",
        "tittel": "Hvem har ansvar for vedlikeholdet?",
        "tekst": "Utleiers vedlikeholdsplikt og hva du som leier selv må holde i orden.",
        "url": "https://www.forbrukerradet.no/forside/bolig/husleie/vedlikehold/",
        "kilde": "forbrukerradet",
    },
    {
        "rolle": "leietaker",
        "tittel": "Når utleier vil inn",
        "tekst": "Utleier kan ikke gå inn i boligen din uten samtykke, med unntak av tilsyn, vedlikehold eller akutt fare.",
        "url": "https://leieboerforeningen.no/rettigheter/nar-utleier-vil-inn",
        "kilde": "leieboerforeningen",
    },
    {
        "rolle": "leietaker",
        "tittel": "Feil og mangler ved overtakelse",
        "tekst": "Slik dokumenterer og reklamerer du over mangler når du flytter inn.",
        "url": "https://leieboerforeningen.no/rettigheter/feil-og-mangler-ved-overtakelse-av-bolig",
        "kilde": "leieboerforeningen",
    },
    {
        "rolle": "leietaker",
        "tittel": "Husleietvistutvalget (HTU)",
        "tekst": "Gratis behandling av tvister om husleie, depositum og oppsigelse. Begge parter kan klage.",
        "url": "https://htu.no/",
        "kilde": "htu",
    },
    {
        "rolle": "leietaker",
        "tittel": "Send inn klage til Husleietvistutvalget",
        "tekst": "Skjema og veiledning for å klage inn en sak til HTU.",
        "url": "https://htu.no/klage-og-tilsvar/send-inn-klage",
        "kilde": "htu",
    },
    {
        "rolle": "leietaker",
        "tittel": "Skader og vedlikehold",
        "tekst": "Husbankens oversikt over hva som er normal slitasje, skader og hvem som betaler.",
        "url": "https://husbanken.no/husleie/skader-og-vedlikehold",
        "kilde": "husbanken",
    },
    {
        "rolle": "leietaker",
        "tittel": "Utleiers tilgang til boligen",
        "tekst": "Husbankens gjennomgang av når utleier kan kreve adgang til boligen din.",
        "url": "https://husbanken.no/husleie/utleiers-tilgang-til-boligen",
        "kilde": "husbanken",
    },
    {
        "rolle": "leietaker",
        "tittel": "Husleie",
        "tekst": "Forbrukerrådets samleside om husleie, kontrakt og depositsikkerhet.",
        "url": "https://www.forbrukerradet.no/forside/bolig/husleie/husleie/",
        "kilde": "forbrukerradet",
    },
    # ---------------- Begge ----------------
    {
        "rolle": "begge",
        "tittel": "Husleieloven (lov 26. mars 1999 nr. 17)",
        "tekst": "Lovteksten i sin helhet på Lovdata. Loven går foran private avtaler.",
        "url": "https://lovdata.no/dokument/NL/lov/1999-03-26-17",
        "kilde": "lovdata",
    },
    {
        "rolle": "begge",
        "tittel": "Huseierne – alt om utleie",
        "tekst": "Huseiernes Landsforbunds samlede sider om utleie: kontrakter, skatt, forsikring og juss.",
        "url": "https://www.huseierne.no/alt-om-bolig/utleie/",
        "kilde": "huseierne",
    },
]

# Kort regeloversikt vist i appen. Formulert nøytralt for begge parter.
REGLER = [
    {
        "tema": "Husleie og tillegg",
        "tekst": "Leien skal fastsettes til et bestemt beløp. Bare strøm og brensel, og målt forbruk av vann og avløp, kan avtales som tillegg. Kommunale avgifter og felleskostnader må inngå i leien.",
        "hjemmel": "Husleieloven §§ 3-1, 4-1",
        "url": "https://lovdata.no/dokument/NL/lov/1999-03-26-17/KAPITTEL_3",
    },
    {
        "tema": "Depositum og garanti",
        "tekst": "Depositumet kan være maks seks måneders leie, alltid på sperret konto i leierens navn. Utleier betaler opprettelsen, rentene tilhører leier. Forskuddsleie utover én måned er ikke tillatt.",
        "hjemmel": "Husleieloven § 3-5",
        "url": "https://lovdata.no/dokument/NL/lov/1999-03-26-17/KAPITTEL_3",
    },
    {
        "tema": "Endring av leien",
        "tekst": "Årlig KPI-regulering med én måneds skriftlig varsel. Etter to år og seks måneder kan begge parter kreve gjengs leie med seks måneders varsel.",
        "hjemmel": "Husleieloven §§ 4-2, 4-3",
        "url": "https://www.huseierne.no/alt-om-bolig/leie-ut-bolig/under-utleie/regulering-av-leien/",
    },
    {
        "tema": "Oppsigelse",
        "tekst": "Alminnelig frist er tre måneder til utløpet av en kalendermåned (én måned for hybel, garasje og bod). Utleier må ha saklig grunn og si opp skriftlig og begrunnet; leier kan protestere innen én måned.",
        "hjemmel": "Husleieloven §§ 9-4 til 9-8",
        "url": "https://www.huseierne.no/alt-om-bolig/utleie/avslutte-leieforholdet/oppsigelse-av-husleieavtale/",
    },
    {
        "tema": "Vedlikehold og skader",
        "tekst": "Utleier har hovedansvaret for vedlikehold av boligen (§ 10-2). Leier vedlikeholder låser, kraner, WC, kontakter, brytere, varmtvannstank og inventar, og varsler om skader (§ 10-3).",
        "hjemmel": "Husleieloven §§ 10-2, 10-3",
        "url": "https://huseierne.no/alt-om-bolig/utleie/under-leieforholdet/vedlikehold-av-leieobjekt",
    },
    {
        "tema": "Utleiers adgang",
        "tekst": "Leier har eksklusiv bruksrett. Utleier kan kreve adgang ved vanlig tilsyn, pliktig vedlikehold eller for å hindre skade – med rimelig varsel.",
        "hjemmel": "Husleieloven § 5-6",
        "url": "https://huseierne.no/alt-om-bolig/utleie/under-leieforholdet/utleiers-adgang-til-leieobjektet",
    },
    {
        "tema": "Tvister",
        "tekst": "Uenighet om husleie, depositum eller oppsigelse kan bringes inn for Husleietvistutvalget (HTU) av begge parter.",
        "hjemmel": "Husleietvistutvalget",
        "url": "https://htu.no/",
    },
]

# Tekst til «Hva tallene betyr» i kalkulatoren.
def _fmt(v: float, dec: int = 0) -> str:
    if dec:
        s = f"{abs(v):,.{dec}f}".replace(",", "\u202f").replace(".", ",")
    else:
        s = f"{abs(round(v)):,}".replace(",", "\u202f")
    return ("−" if v < 0 else "") + s


def tolkning(metrics: dict) -> list[dict]:
    """Enkle, ærlige tolkninger av nøkkeltallene. Returnerer nivå + tekst."""
    ut = []
    cf = metrics["month1_cash_flow"]
    dscr = metrics["dscr_y1"]
    ltv = metrics["ltv_at_purchase"]
    if cf < 0:
        ut.append({"niva": "negativ", "tekst": f"Kontantstrømmen er negativ i måned 1 ({_fmt(cf)} kr). Du må dekke {_fmt(abs(cf))} kr av lånet selv hver måned."})
    else:
        ut.append({"niva": "positiv", "tekst": f"Leien dekker alle kostnader og lånet, med {_fmt(cf)} kr igjen per måned før skatt."})
    if dscr < 1.0:
        ut.append({"niva": "negativ", "tekst": "Gjeldsdekningsgrad under 1,0: Netto leieinntekt dekker ikke lånebetalingene."})
    elif dscr < 1.2:
        ut.append({"niva": "advarsel", "tekst": f"Gjeldsdekningsgrad {_fmt(dscr, 2)} er tynn. En renteøkning eller ledig måned kan gi underskudd."})
    else:
        ut.append({"niva": "positiv", "tekst": f"Gjeldsdekningsgrad {_fmt(dscr, 2)} gir en buffer på {_fmt((dscr - 1) * 100)} % før leien ikke dekker lånet."})
    if ltv > 0.85:
        ut.append({"niva": "advarsel", "tekst": f"Belåningsgrad {_fmt(ltv * 100)} % er høy. Egenkapitalen tåler lite fall i boligprisene."})
    else:
        ut.append({"niva": "positiv", "tekst": f"Belåningsgrad {_fmt(ltv * 100)} % – egenkapitalen er {_fmt(metrics['down_payment'])} kr."})
    return ut
