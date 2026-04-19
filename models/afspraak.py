from __future__ import annotations
from datetime import datetime, date
from enum import IntEnum
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class AfspraakStatus(IntEnum):
    STATUS1 = 1
    AGENDA_ITEM = 2
    STATUS3 = 3
    STATUS4 = 4
    LES_VERVALLEN = 5
    STATUS6 = 6
    LES_INGEROOSTERD = 7
    STATUS8 = 8
    STATUS9 = 9
    STATUS10 = 10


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
    type: int = Field(alias="Type")
    subtype: int = Field(alias="Subtype")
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
