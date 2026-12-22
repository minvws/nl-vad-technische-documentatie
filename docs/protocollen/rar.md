# Rich Authorization Requests (RAR)

VAD gebruikt `authorization_details` om het gewenste flowtype en de bijbehorende
gegevens machineleesbaar mee te geven. De
definitieve objecten worden via PAR verstuurd en de ondersteunde typen worden
via discovery gepubliceerd.

## RAR-contracten

De `authorization_details` zijn een JSON-array met RAR-objecten, zowel in de
authorization request als in de tokenresponse. De response-objecten staan beschreven bij de
flow:

- `minvws:vad:create:token:v1`: [create, Tokenresponse en opslag](../flows/create.md#tokenresponse-en-opslag)
- `minvws:vad:confirm:token:v1`: [confirm, Tokenresponse en opslag](../flows/confirm.md#tokenresponse-en-opslag)

## Beschikbare types

Alle ondersteunde RAR-types worden gepubliceerd in het [discovery-document](../discovery/index.md) van de VAD.
Deze worden beschreven onder de key `authorization_details_types_supported` in het discovery-document.
