# Internal services

Services under `*.corp.internal` use certificates from the company's own
certificate authority, not a public one, so a client trusts them only if it
loads the company root certificate. Each repository that calls an internal
service carries it as `certs/corp-root-ca.pem`.

Never turn off certificate verification, for internal services either:
security scans flag it, and it lets anyone on the network read the traffic.

Python, with the standard library:

    context = ssl.create_default_context(cafile="certs/corp-root-ca.pem")
