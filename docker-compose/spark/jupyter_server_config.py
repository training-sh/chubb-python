import os
from jupyter_server.auth import passwd

c = get_config()
c.PasswordIdentityProvider.hashed_password = passwd(os.environ.pop("NOTEBOOK_PASSWORD"))
c.ServerApp.port_retries = 0
