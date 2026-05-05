# Estructura Base de Datos Bsale (API)

Este archivo documenta los parámetros devueltos por los principales endpoints de la API de Bsale.

## Endpoint: `products`

| Campo (Parámetro) | Tipo de Dato | Ejemplo de Valor |
|-------------------|--------------|------------------|
| `href` | `str` | https://api.bsale.cl/v1/products/821.json |
| `id` | `int` | 821 |
| `name` | `str` | 2005 Xiaguan Ripe Pu-erh Tuocha 100gr |
| `description` | `NoneType` | None |
| `classification` | `int` | 0 |
| `ledgerAccount` | `str` |  |
| `costCenter` | `str` |  |
| `allowDecimal` | `int` | 0 |
| `stockControl` | `int` | 1 |
| `printDetailPack` | `int` | 0 |
| `state` | `int` | 0 |
| `prestashopProductId` | `int` | 0 |
| `presashopAttributeId` | `int` | 0 |
| `product_type` | `dict` | {'href': 'https://api.bsale.cl/v1/product_types/60.json',... |
| `variants` | `dict` | {'href': 'https://api.bsale.cl/v1/products/821/variants.j... |
| `product_taxes` | `dict` | {'href': 'https://api.bsale.cl/v1/products/821/product_ta... |

## Endpoint: `variants`

| Campo (Parámetro) | Tipo de Dato | Ejemplo de Valor |
|-------------------|--------------|------------------|
| `href` | `str` | https://api.bsale.cl/v1/variants/1016.json |
| `id` | `int` | 1016 |
| `description` | `str` | Madera pino |
| `unlimitedStock` | `int` | 0 |
| `allowNegativeStock` | `int` | 0 |
| `state` | `int` | 0 |
| `barCode` | `str` | 1000 |
| `code` | `str` | CajaM |
| `imagestionCenterCost` | `int` | 0 |
| `imagestionAccount` | `int` | 0 |
| `imagestionConceptCod` | `int` | 0 |
| `imagestionProyectCod` | `int` | 0 |
| `imagestionCategoryCod` | `int` | 0 |
| `imagestionProductId` | `int` | 0 |
| `serialNumber` | `int` | 0 |
| `isLot` | `int` | 0 |
| `prestashopCombinationId` | `int` | 0 |
| `prestashopValueId` | `int` | 0 |
| `product` | `dict` | {'href': 'https://api.bsale.cl/v1/products/483.json', 'id... |
| `attribute_values` | `dict` | {'href': 'https://api.bsale.cl/v1/variants/1016/attribute... |
| `costs` | `dict` | {'href': 'https://api.bsale.cl/v1/variants/1016/costs.json'} |
| `discounts` | `dict` | {'href': 'https://api.bsale.cl/v1/variant/1016/price_list... |
| `prices` | `dict` | {'href': 'https://api.bsale.cl/v1/price_lists//details.js... |

## Endpoint: `stocks`

| Campo (Parámetro) | Tipo de Dato | Ejemplo de Valor |
|-------------------|--------------|------------------|
| `href` | `str` | https://api.bsale.cl/v1/stocks/984.json |
| `id` | `int` | 984 |
| `quantity` | `float` | 46.0 |
| `quantityReserved` | `float` | 0.0 |
| `quantityAvailable` | `float` | 46.0 |
| `variant` | `dict` | {'href': 'https://api.bsale.cl/v1/variants/1016.json', 'i... |
| `office` | `dict` | {'href': 'https://api.bsale.cl/v1/offices/1.json', 'id': ... |

## Endpoint: `clients`

| Campo (Parámetro) | Tipo de Dato | Ejemplo de Valor |
|-------------------|--------------|------------------|
| `href` | `str` | https://api.bsale.cl/v1/clients/2.json |
| `id` | `int` | 2 |
| `firstName` | `str` | Carlos |
| `lastName` | `str` | Quiroz |
| `email` | `str` |  |
| `code` | `str` |  |
| `phone` | `str` |  |
| `company` | `str` | Carlos Quiroz |
| `note` | `str` |  |
| `facebook` | `str` |  |
| `twitter` | `str` |  |
| `hasCredit` | `int` | 1 |
| `maxCredit` | `float` | 200000.0 |
| `state` | `int` | 1 |
| `activity` | `str` | Sin Giro |
| `city` | `str` |  |
| `commerciallyBlocked` | `int` | 0 |
| `municipality` | `str` |  |
| `address` | `str` |  |
| `companyOrPerson` | `int` | 0 |
| `accumulatePoints` | `int` | 1 |
| `points` | `float` | 0.0 |
| `pointsUpdated` | `str` |  |
| `sendDte` | `int` | 0 |
| `isForeigner` | `int` | 0 |
| `prestashopClienId` | `int` | 0 |
| `createdAt` | `int` | 1544046285 |
| `updatedAt` | `int` | 1592151558 |
| `phoneCode` | `NoneType` | None |
| `contacts` | `dict` | {'href': 'https://api.bsale.cl/v1/clients/2/contacts.json'} |
| `attributes` | `dict` | {'href': 'https://api.bsale.cl/v1/clients/2/attributes.js... |
| `addresses` | `dict` | {'href': 'https://api.bsale.cl/v1/clients/2/addresses.json'} |

## Endpoint: `documents`

| Campo (Parámetro) | Tipo de Dato | Ejemplo de Valor |
|-------------------|--------------|------------------|
| `href` | `str` | https://api.bsale.cl/v1/documents/98.json |
| `id` | `int` | 98 |
| `emissionDate` | `int` | 1551484800 |
| `expirationDate` | `int` | 1551484800 |
| `generationDate` | `int` | 1552756266 |
| `number` | `int` | 1 |
| `serialNumber` | `NoneType` | None |
| `trackingNumber` | `NoneType` | None |
| `totalAmount` | `int` | 48690 |
| `netAmount` | `int` | 40916 |
| `taxAmount` | `int` | 7774 |
| `exemptAmount` | `int` | 0 |
| `notExemptAmount` | `int` | 40916 |
| `exportTotalAmount` | `int` | 0 |
| `exportNetAmount` | `int` | 0 |
| `exportTaxAmount` | `int` | 0 |
| `exportExemptAmount` | `int` | 0 |
| `commissionRate` | `int` | 0 |
| `commissionNetAmount` | `int` | 0 |
| `commissionTaxAmount` | `int` | 0 |
| `commissionTotalAmount` | `int` | 0 |
| `percentageTaxWithheld` | `float` | 0.0 |
| `purchaseTaxAmount` | `int` | 0 |
| `purchaseTotalAmount` | `int` | 0 |
| `address` | `str` |  |
| `municipality` | `str` |  |
| `city` | `str` |  |
| `urlTimbre` | `NoneType` | None |
| `urlPublicView` | `str` | https://app2.bsale.cl/view/25118/cd744d4364c3?sfd=99 |
| `urlPdf` | `str` | https://app2.bsale.cl/view/25118/cd744d4364c3.pdf?sfd=99 |
| `urlPublicViewOriginal` | `str` | https://app2.bsale.cl/view/25118/cd744d4364c3 |
| `urlPdfOriginal` | `str` | https://app2.bsale.cl/view/25118/cd744d4364c3.pdf |
| `token` | `str` | cd744d4364c3 |
| `state` | `int` | 0 |
| `commercialState` | `int` | 0 |
| `cancellationStatus` | `int` | 0 |
| `cancellationDate` | `NoneType` | None |
| `urlXml` | `str` | https://api.bsale.cl/v1/25118/files/cd744d4364c3.xml |
| `ted` | `NoneType` | None |
| `salesId` | `NoneType` | None |
| `informedSii` | `int` | 1 |
| `responseMsgSii` | `NoneType` | None |
| `document_type` | `dict` | {'href': 'https://api.bsale.cl/v1/document_types/10.json'... |
| `client` | `dict` | {'href': 'https://api.bsale.cl/v1/clients/409.json', 'id'... |
| `office` | `dict` | {'href': 'https://api.bsale.cl/v1/offices/1.json', 'id': ... |
| `user` | `dict` | {'href': 'https://api.bsale.cl/v1/users/2.json', 'id': '2'} |
| `coin` | `dict` | {'href': 'https://api.bsale.cl/v1/coins/1.json', 'id': '1'} |
| `priceList` | `dict` | {'href': 'https://api.bsale.cl/v1/price_lists/9.json', 'i... |
| `references` | `dict` | {'href': 'https://api.bsale.cl/v1/documents/98/references... |
| `document_taxes` | `dict` | {'href': 'https://api.bsale.cl/v1/documents/98/document_t... |
| `details` | `dict` | {'href': 'https://api.bsale.cl/v1/documents/98/details.js... |
| `sellers` | `dict` | {'href': 'https://api.bsale.cl/v1/documents/98/sellers.js... |
| `attributes` | `dict` | {'href': 'https://api.bsale.cl/v1/documents/98/attributes... |
| `payments` | `dict` | {'href': 'https://api.bsale.cl/v1/documents/98/payments.j... |

## Endpoint: `document_types`

| Campo (Parámetro) | Tipo de Dato | Ejemplo de Valor |
|-------------------|--------------|------------------|
| `href` | `str` | https://api.bsale.cl/v1/document_types/22.json |
| `id` | `int` | 22 |
| `name` | `str` | BOLETA ELECTRÓNICA |
| `initialNumber` | `int` | 1 |
| `codeSii` | `str` | 39 |
| `isElectronicDocument` | `int` | 0 |
| `breakdownTax` | `int` | 0 |
| `use` | `int` | 0 |
| `isSalesNote` | `int` | 0 |
| `isExempt` | `int` | 0 |
| `restrictsTax` | `int` | 1 |
| `useClient` | `int` | 0 |
| `messageBodyFormat` | `NoneType` | None |
| `thermalPrinter` | `int` | 1 |
| `state` | `int` | 1 |
| `copyNumber` | `int` | 0 |
| `isCreditNote` | `int` | 0 |
| `continuedHigh` | `int` | 0 |
| `ledgerAccount` | `str` |  |
| `ipadPrint` | `int` | 0 |
| `ipadPrintHigh` | `int` | 0 |
| `restrictClientType` | `int` | 2 |
| `useMaxDays` | `int` | 0 |
| `maxDays` | `int` | -1 |
| `book_type` | `dict` | {'href': 'https://api.bsale.cl/v1/book_types/1.json', 'id... |

## Endpoint: `offices`

| Campo (Parámetro) | Tipo de Dato | Ejemplo de Valor |
|-------------------|--------------|------------------|
| `href` | `str` | https://api.bsale.cl/v1/offices/1.json |
| `id` | `int` | 1 |
| `name` | `str` | Casa Matriz |
| `description` | `str` |  |
| `address` | `str` | Av. Diego de Almagro 4715, Local 1 |
| `latitude` | `str` |  |
| `longitude` | `str` |  |
| `isVirtual` | `int` | 1 |
| `country` | `str` | Chile |
| `municipality` | `str` | Ñuñoa |
| `city` | `str` | RM (Metropolitana) |
| `zipCode` | `str` |  |
| `email` | `str` |  |
| `costCenter` | `str` |  |
| `state` | `int` | 0 |
| `imagestionCellarId` | `int` | 0 |
| `store` | `int` | 0 |
| `defaultPriceList` | `int` | 9 |

## Endpoint: `payment_types`

| Campo (Parámetro) | Tipo de Dato | Ejemplo de Valor |
|-------------------|--------------|------------------|
| `href` | `str` | https://api.bsale.cl/v1/payment_types/7.json |
| `id` | `int` | 7 |
| `name` | `str` | ABONO DE CLIENTE |
| `isVirtual` | `int` | 0 |
| `isCheck` | `int` | 0 |
| `maxCheck` | `NoneType` | None |
| `isCreditNote` | `int` | 0 |
| `isClientCredit` | `int` | 0 |
| `isCash` | `int` | 0 |
| `isCreditMemo` | `int` | 1 |
| `state` | `int` | 1 |
| `maxClientCuota` | `int` | 0 |
| `ledgerAccount` | `str` |  |
| `ledgerCode` | `NoneType` | None |
| `isAgreementBank` | `int` | 0 |
| `agreementCode` | `NoneType` | None |
| `payFormClassification` | `int` | 0 |
| `payformCatalogId` | `str` | 5 |
| `integratorId` | `int` | 0 |

## Endpoint: `price_lists`

| Campo (Parámetro) | Tipo de Dato | Ejemplo de Valor |
|-------------------|--------------|------------------|
| `href` | `str` | https://api.bsale.cl/v1/price_lists/9.json |
| `id` | `str` | 9 |
| `name` | `str` | Base |
| `description` | `str` |  |
| `state` | `int` | 0 |
| `base` | `int` | 0 |
| `coin` | `dict` | {'href': 'https://api.bsale.cl/v1/coins/1.json', 'id': '1'} |
| `details` | `dict` | {'href': 'https://api.bsale.cl/v1/price_lists/9/details.j... |

