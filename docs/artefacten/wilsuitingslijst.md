# Wilsuitingslijst (list_of_consent)

## Totstandkoming

De [wilsuitingslijst (WUL)](../begrippen/wilsuitingslijst.md) wordt door de
VAD uitgegeven na een geslaagde [create:v1](../flows/create.md)- of
[confirm:v1](../flows/confirm.md)-flow. De WUL zit in de
tokenresponse in de [`authorization_details`](../protocollen/rar.md), in het
veld `list_of_consent`.

Naast de WUL bevatten de `authorization_details` de `care_providers`: per
zorgaanbieder de verleende `scopes`, versleuteld met de
[`recipient_key`](../cryptografieprofiel/index.md#recipient-key) van de transactie.
Zorgaanbieders zonder toestemming staan erin met `scopes: []`.

Daarnaast bevatten de `authorization_details` de `list_of_consent_identifier`:
een stabiele identifier van de WUL. De client behandelt de waarde als
ondoorzichtige string en interpreteert hem niet.

## Gebruik

De client stuurt de WUL mee als invoer van:

- de [confirm:v1](../flows/confirm.md)-flow, in het veld `list_of_consent_jwe` van de `authorization_details`;
- de [WUB aanvragen](../flows/wub-aanvragen.md) flow, in het veld `list_of_consent` van de [JSON-request](../flows/wub-aanvragen.md#json-request), of als formparameter `list_of_consent` van de [formencoded request](../flows/wub-aanvragen.md#formencoded-request) die wordt uitgefaseerd.

De VAD ontsleutelt de WUL, controleert de signatuur en controleert of de `jti`
overeenkomt met de meest recente WUL in de [VAD-sessie](../begrippen/vad-sessie.md).

## Eigenschappen

- De WUL is door de VAD ondertekend en versleuteld. Voor de client is de WUL opaak: de client interpreteert de WUL niet en stuurt deze volledig en ongewijzigd mee.
- De WUL is gebonden aan de DVP-client en de actieve gebruiker.
- Iedere geslaagde create- of confirm-flow levert een nieuwe WUL op, ook wanneer de selectie ongewijzigd blijft. De nieuwe WUL vervangt direct de oude; de oude WUL is daarna niet meer bruikbaar.
- Iedere WUL heeft een eigen `list_of_consent_identifier`; bij een nieuwe WUL hoort een nieuwe identifier. De client kan hem gebruiken om te controleren voor welke WUL de [WUB's](../begrippen/wilsuitingsbewijs.md) zijn gemaakt, zie [WUB aanvragen](../flows/wub-aanvragen.md#response-en-opslag).

## Opslag en verwerking

De client bewaart per gebruiker de volledige, ongewijzigde WUL, de bijbehorende
`list_of_consent_identifier` en de ontsleutelde `care_providers`. Vervang de
oude WUL en de identifier pas nadat de nieuwe tokenresponse succesvol is
verwerkt en opgeslagen, en vervang ze samen.
