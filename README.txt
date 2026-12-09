Mr.S Intelligence

Public-source intelligence (OSINT) utility for responsible research and
defensive security.

Mr.S Intelligence is a command-line and desktop tool that gathers
limited information from public-facing websites, public internet
infrastructure records, and numbering-plan metadata. It is intended for
legitimate research, learning, and authorized defensive security work.

Mr.S Intelligence is not a doxxing tool. It is not designed to expose,
intimidate, stalk, harass, impersonate, or target private individuals.
Use it only for lawful purposes and only when you have an appropriate
legal basis and any required authorization.

  Important: Calling information “public” does not make every collection
  or use of it lawful. Users are responsible for complying with
  applicable privacy, data-protection, cybercrime, and third-party
  platform rules.

What it does

  ---------------------------------------------------------------------
  Module                             Function
  ---------------------------------- ----------------------------------
  user                               Checks public profile URLs on the
                                     platforms listed in
                                     mrs_intel/sites.py for a supplied
                                     username.

  email                              Checks email syntax, looks up the
                                     domain’s public MX records,
                                     performs a best-effort SMTP
                                     recipient check, and checks for a
                                     related Gravatar profile.

  phone                              Parses a phone number using the
                                     phonenumbers library and returns
                                     numbering-plan metadata such as
                                     country/region, carrier range,
                                     line type, and time zones where
                                     available.

  domain                             Retrieves public DNS and WHOIS
                                     information, requests IP
                                     geolocation for resolved IPv4
                                     addresses, and queries
                                     certificate-transparency data for
                                     discovered subdomains.

  Reports                            Can save results as JSON or HTML
                                     files selected by the user.
  ---------------------------------------------------------------------

Results are informational and may be incomplete, blocked, inaccurate, or
outdated. A username match does not prove that an account belongs to a
particular person. An SMTP response does not prove that a mailbox is
deliverable or controlled by a specific person. Phone metadata does not
identify the subscriber.

What it does not do

Mr.S Intelligence does not: - Log in to accounts or bypass
authentication. - Bypass two-factor authentication or CAPTCHAs. - Access
private accounts or private databases. - Crack passwords or exploit
vulnerabilities. - Establish someone’s real-world identity from a
username, email address, or phone number. - Guarantee that a result is
correct or that a target has consented to being investigated.

The tool makes network requests to public websites and third-party
lookup services. It is therefore not an offline tool, and use of it may
be visible to those services.

Responsible-use rules

Use Mr.S Intelligence only: - For your own accounts, domains, systems,
or information; or - For work where you have explicit authorization,
such as a properly scoped client engagement, approved security
assessment, or controlled lab.

Do not use it to: - Dox, stalk, harass, threaten, intimidate, or
impersonate anyone. - Compile or publish personal information to shame,
endanger, or target someone. - Investigate people without an appropriate
lawful basis or authorization. - Circumvent access controls, platform
restrictions, or rate limits. - Make decisions about a person based
solely on automated results.

Respect the terms, acceptable-use rules, and rate limits of every
third-party service you query. Stop if a service blocks or disallows
your requests.

The first-run agreement is an additional reminder of these
responsibilities. Accepting it does not grant permission to investigate
another person, replace consent, or make an otherwise unlawful activity
lawful.

Privacy and external services

The application runs on the user’s device and the inspected source code
does not implement a Mr.S Intelligence user-account system, central
investigation database, or built-in analytics/telemetry service.

However, lookups send requests to external services. Depending on the
module, these can include: - The public profile platforms configured in
mrs_intel/sites.py. - DNS resolvers and WHOIS services. - Gravatar. -
ip-api.com for IP geolocation. - crt.sh for certificate-transparency
information. - Mail servers for the supplied email domain during the
SMTP check.

Those services may receive query inputs and technical connection
information, and may process or retain them under their own policies.
Mr.S Intelligence does not control their practices.

JSON and HTML reports are saved locally to the path chosen by the user.
Reports may contain personal data. Keep them secure and delete them when
no longer needed. Do not commit reports, target lists, or other
investigation data to a public repository.

See PRIVACY.txt for the project privacy notice. Review it before using
the tool. If that file is not present in your copy, consult the
repository for the current version.

Installation

Requirements: Python 3.10 or later is recommended.

1.  Clone or download this repository.
2.  Open a terminal in the project directory.
3.  Install dependencies:

    python -m pip install -r requirements.txt

4.  Start the command-line interface:

    python main.py

To start the desktop GUI:

    python gui_main.py

On Windows, build.bat is provided to build a standalone executable. Run
it from a Windows command prompt with the required Python dependencies
installed.

Command-line usage

    python main.py user <handle> [-a] [-j report.json] [-H report.html]
    python main.py email <address> [--deep]
    python main.py phone <number>
    python main.py domain <domain>
    python main.py all [--handle HANDLE] [--address EMAIL] [--number PHONE] [--domain DOMAIN]
    python main.py sites

Examples using placeholders:

    python main.py user example_handle
    python main.py email example@example.com
    python main.py phone +15551234567
    python main.py domain example.com
    python main.py sites

Common options: - -j, --json FILE: write a JSON report. -
-H, --html FILE: write an HTML report. - -t, --timeout SECONDS: set the
per-request timeout. - -T, --threads NUMBER: set username-scan
concurrency. - -a, --all: include username platforms where no profile
was found. - --deep on the email command: also run domain reconnaissance
for the email domain.

Use only placeholder or authorized targets when testing.

Interpreting results

For username checks, statuses include: - found: the platform response
matched the tool’s current detection logic; this is not proof of
identity. - not_found: the response matched the tool’s current not-found
logic; this is not definitive proof that no account exists. - blocked:
the request was blocked, rate-limited, or challenged; it is not evidence
that an account exists or does not exist. - error: the request failed.

Email, phone, DNS, WHOIS, geolocation, and certificate-transparency
results also have limitations. Verify important findings independently
and do not treat tool output as a definitive conclusion.

Project structure

    .
    ├── main.py
    ├── gui_main.py
    ├── requirements.txt
    ├── build.bat
    └── mrs_intel/
        ├── cli.py
        ├── gui.py
        ├── consent.py
        ├── core.py
        ├── username.py
        ├── email.py
        ├── phone.py
        ├── domain.py
        ├── report.py
        ├── sites.py
        └── assets/

Legal and licensing

This project is provided for lawful research, education, and authorized
defensive security use. You are responsible for ensuring that your use
complies with the laws that apply to you, including applicable
cybercrime, privacy, and personal-data-protection laws, as well as
third-party terms.

The project is provided under the terms in LICENSE. The licence and
first-run agreement do not waive legal obligations or guarantee that a
particular use is lawful.

This README is informational and is not legal advice or a certification
of compliance in any country.

Contributing

Contributions that improve accuracy, transparency, privacy, safety,
documentation, or responsible-use controls are welcome. Do not submit
features intended to bypass authentication, evade platform restrictions,
facilitate doxxing, or enable harassment.

When proposing changes, describe what data the feature accesses, which
external services it contacts, and how it affects user privacy.

------------------------------------------------------------------------

Mr.S Intelligence — public-source research, responsibly.
