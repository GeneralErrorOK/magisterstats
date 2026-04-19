from __future__ import annotations
from datetime import datetime, date
from enum import IntEnum
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


# https://github.com/simplyGits/MagisterJS/blob/master/src/appointment.js


class AfspraakStatus(IntEnum):
    ONBEKEND = 0
    GEROOSTERD_AUTOMATISCH = 1
    GEROOSTERD_HANDMATIG = 2
    GEWIJZIGD = 3
    VERVALLEN_HANDMATIG = 4
    VERVALLEN_AUTOMATISCH = 5
    IN_GEBRUIK = 6
    AFGESLOTEN = 7
    INGEZET = 8
    VERPLAATST = 9
    GEWIJZIGD_EN_VERPLAATST = 10


class AfspraakType(IntEnum):
    ONBEKEND = 0
    PERSOONLIJK = 1
    ALGEMEEN = 2
    SCHOOLBREED = 3
    STAGE = 4
    INTAKE = 5
    ROOSTERVRIJ = 6
    KWT = 7
    STANDBY = 8
    BLOKKADE = 9
    OVERIG = 10
    BLOKKADE_LOKAAL = 11
    BLOKKADE_KLAS = 12
    LES = 13
    STUDIEHUIS = 14
    ROOSTERVRIJE_STUDIE = 15
    PLANNING = 16
    MAATREGELEN = 101
    PRESENTATIES = 102
    EXAMENROOSTER = 103


class AfspraakSubtype(IntEnum):
    ONBEKEND = 0
    HUISWERK = 1
    PROEFWERK = 2
    TENTAMEN = 3
    SO = 4
    MO = 5
    INFORMATIE = 6
    AANTEKENING = 7


class Link(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    rel: str = Field(alias="Rel")
    href: str = Field(alias="Href")


class Vak(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    id: int = Field(alias="Id")
    naam: str = Field(alias="Naam")


class Docent(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    id: int = Field(alias="Id")
    naam: str = Field(alias="Naam")
    docentcode: str = Field(alias="Docentcode")


class Lokaal(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    naam: str = Field(alias="Naam")


class Wekelijks(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    interval: int = Field(alias="Interval")
    dagen: int = Field(alias="Dagen")


class Dagelijks(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    is_elke_werkdag: Optional[bool] = Field(alias="IsElkeWerkdag")


class Herhaling(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    begin_datum: date = Field(alias="BeginDatum")
    eind_datum: date = Field(alias="EindDatum")
    wekelijks: Optional[Wekelijks] = Field(alias="Wekelijks", default=None)
    dagelijks: Optional[Dagelijks] = Field(alias="Dagelijks", default=None)


class Afspraak(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    id: int = Field(alias="Id")
    externe_id: Optional[str] = Field(alias="ExterneId")
    links: list[Link] = Field(alias="Links")
    start: datetime = Field(alias="Start")
    einde: datetime = Field(alias="Einde")
    lesuur_van: Optional[int] = Field(alias="LesuurVan")
    lesuur_tot_met: Optional[int] = Field(alias="LesuurTotMet")
    duurt_hele_dag: bool = Field(alias="DuurtHeleDag")
    omschrijving: Optional[str] = Field(alias="Omschrijving")
    lokatie: Optional[str] = Field(alias="Lokatie")
    status: AfspraakStatus = Field(alias="Status")
    type: AfspraakType = Field(alias="Type")
    subtype: AfspraakSubtype = Field(alias="Subtype")
    is_online_deelname: bool = Field(alias="IsOnlineDeelname")
    weergave_type: int = Field(alias="WeergaveType")
    inhoud: Optional[str] = Field(alias="Inhoud")
    opmerking: Optional[str] = Field(alias="Opmerking")
    info_type: int = Field(alias="InfoType")
    aantekening: Optional[str] = Field(alias="Aantekening")
    afgerond: bool = Field(alias="Afgerond")
    herhaal_status: int = Field(alias="HerhaalStatus")
    herhaling: Optional[Herhaling] = Field(alias="Herhaling")
    vakken: list[Vak] = Field(alias="Vakken")
    docenten: list[Docent] = Field(alias="Docenten")
    lokalen: list[Lokaal] = Field(alias="Lokalen")
    groepen: Optional[list] = Field(alias="Groepen")
    opdracht_id: int = Field(alias="OpdrachtId")
    heeft_bijlagen: bool = Field(alias="HeeftBijlagen")
    bijlagen: Optional[list] = Field(alias="Bijlagen")
