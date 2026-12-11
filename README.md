# Conciliació Bancaria

> **This project is not maintained.** It is published as-is, for reference.
> Issues and pull requests won't be reviewed.

A [Frappe](https://frappeframework.com) app that turns the Excel statements
exported by different banks into one standard table of categorised
transactions.

Every bank exports its account movements with a different layout and its own
wording for each kind of movement. This app reads those files, normalises them
to a common set of columns, maps each bank description to one of your own
standard concepts, and exports the result as a clean Excel file.

## How it works

1. Open the dashboard at `/bank_report_dashboard` (you must be logged in).
2. Pick a bank and upload its statement (`.xls` / `.xlsx`).
3. The statement is parsed and shown as a table with the columns
   `CONCEPT`, `OPDATE`, `DESCRIPTION`, `AMOUNT` and `FINALBALANCE`.
4. Each description is looked up in the *Concept Equivalence* records of that
   bank. The comparison ignores case, accents and surrounding whitespace.
5. Rows without a match are flagged as *acció requerida* (action required) and
   you choose the right concept from a dropdown.
6. *Exportar Excel* downloads the harmonised table as
   `Extracte <bank> <date> <time>.xlsx`.

Rows are ordered so that every balance equals the previous balance plus the
amount of the movement. A statement whose rows cannot be chained that way
(missing or duplicated movements, for example) is rejected.

The dashboard interface is in Catalan.

## Supported banks

The parser selects the layout from the name of the *Banking Entity*, so the
records must be created with exactly these names:

| Banking Entity name | Header row | Columns | Expected headers |
| --- | --- | --- | --- |
| `BANC DE SABADELL` | 1 | A–D | `F. Operativa`, `Concepto`, `Importe`, `Saldo` |
| `CAIXABANK` | 3 | A–D | `Fecha`, `Movimiento`, `Importe`, `Saldo` |
| `BANC DE SANTANDER` | 8 | A–D | `FECHA OPERACIÓN`, `CONCEPTO`, `IMPORTE EUR`, `SALDO` |
| `BBVA` | 5 | B–E | `Data`, `Concepte`, `Import`, `Disponible` |

Bank names are used only to identify the statement layouts this app can read.
They are trademarks of their respective owners; this project is not affiliated
with, sponsored by or endorsed by any of them.

Dates are expected in `DD/MM/YYYY` format. To support another bank, add its
layout to `extract_excel_data` in
[`conciliacio_bancaria/api/excel_manager.py`](conciliacio_bancaria/api/excel_manager.py).

## Requirements

- Frappe Framework v15, on a [bench](https://github.com/frappe/bench)
- Python 3.10 or newer
- [Doppio](https://github.com/NagariaHussain/doppio), present in the same
  bench: the dashboard imports its frontend helpers from `apps/doppio`

## Installation

```bash
bench get-app https://github.com/NagariaHussain/doppio
bench get-app https://github.com/Qualitas-Social-Tech/conciliacio_bancaria
bench --site <your-site> install-app conciliacio_bancaria
bench build --app conciliacio_bancaria
```

The compiled dashboard is not committed to the repository; `bench build`
generates it.

## Setup

In the Frappe desk, the *Conciliacio Bancaria* workspace links to the data you
need to fill in:

- **Banking Entity** – one record per bank, named as in the table above.
- **Standard Concept** – the categories you want in the exported file.
- **Concept Equivalence** – for a given bank, which original description
  corresponds to which standard concept.

Out of the box, only users with the *System Manager* role can read these
DocTypes and see the workspace. Give read permission on the three DocTypes to
any other role that should use the dashboard.

## Development

The dashboard is a Vue 3 + Vite + Tailwind CSS application in
[`bank_report_dashboard/`](bank_report_dashboard/).

```bash
cd apps/conciliacio_bancaria
yarn install   # also installs the dashboard dependencies
yarn dev       # Vite dev server on port 8080, proxying to the bench
yarn build     # production build into conciliacio_bancaria/public
```

The backend consists of two modules in
[`conciliacio_bancaria/api/`](conciliacio_bancaria/api/): `excel_manager.py`
(parsing and exporting statements) and `user_utils.py` (session helpers).

## License

[MIT](license.txt) © QUALITASSOCIALTECH SCCL and contributors

The project skeleton and a few assets come from other MIT-licensed projects
(Frappe Framework, Doppio, create-vite, Tailwind CSS and Heroicons). Their
copyright notices are in [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
