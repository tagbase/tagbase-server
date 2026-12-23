import hashlib
import logging
import os
import re
import tempfile
from urllib.request import urlopen

logger = logging.getLogger(__name__)


def _staging_dir() -> str:
    """Where staged uploads live. TAGBASE_STAGING_DIR points it at a volume that survives container recreation."""
    configured = os.environ.get("TAGBASE_STAGING_DIR", "").strip()
    if not configured:
        return tempfile.gettempdir()
    os.makedirs(configured, exist_ok=True)
    return configured


TEMP_DIR = _staging_dir()
_URL_SCHEME_PREFIX = re.compile(r"(?:file|ftp|https?)://[^/]*")


def compute_file_sha256(file_name):
    """
    A memory optimised way of computing SHA256 hash for a file.

    :param file_name: The data file to compute a SHA256 hash for.
    :type file_name: str
    """
    hash_sha256 = hashlib.sha256()
    with open(file_name, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_sha256.update(chunk)
    return hash_sha256.hexdigest()


def make_hash_sha256(o):
    hasher = hashlib.sha256()
    hasher.update(repr(make_hashable(o)).encode())
    return hasher.hexdigest()


def make_hashable(o):
    if isinstance(o, (tuple, list)):
        return tuple((make_hashable(e) for e in o))

    if isinstance(o, dict):
        return tuple(sorted((k, make_hashable(v)) for k, v in o.items()))

    if isinstance(o, (set, frozenset)):
        return tuple(sorted(make_hashable(e) for e in o))

    return o


def process_get_input_data(file):
    """
    Capable of acquiring data over HTTP, HTTPS, FTP and FILE protocols.
    Data not already on the filesystem is saved under the process temp directory.
    No explicit cleanup is performed per-se however details of the implementation
    can be found in https://docs.python.org/3/library/tempfile.html#tempfile.TemporaryFile
    All input is expected to have utf-8 encoding.

    :param file: The data file requested through the GET operation.
    :type file: str

    """
    data_file = file
    match = _URL_SCHEME_PREFIX.search(data_file)
    local_data_file = data_file[match.end() :] if match else data_file
    if os.path.isfile(local_data_file):
        data_file = local_data_file
        logger.info("Found '%s' on filesystem.", local_data_file)
    else:
        logger.info("Acquiring '%s' from remote source.", data_file)
        basename = data_file[data_file.rindex("/") + 1 :]
        with tempfile.NamedTemporaryFile(
            dir=TEMP_DIR,
            prefix=f"{basename}.",
            delete=False,
            mode="wb",
        ) as tmp:
            response = urlopen(data_file)
            chunk_size = 16 * 1024
            while True:
                chunk = response.read(chunk_size)
                if not chunk:
                    break
                tmp.write(chunk)
            data_file = tmp.name
    logger.info(data_file)
    return data_file


def process_post_input_data(filename, body):
    """
    Writes POST data (application/octet-stream or text/plain) under the process temp directory.
    No explicit temp cleanup is performed per-se however details of the implementation
    can be found in https://docs.python.org/3/library/tempfile.html#tempfile.TemporaryFile
    All input is expected to have utf-8 encoding.

    :param filename: Explicit name of the file to be written to disk.
    :type filename: str
    :param body: The data submitted via the POST operation.
    :type body: str

    """
    data = body
    filepath = os.path.join(TEMP_DIR, filename)
    with open(filepath, mode="wb") as f:
        f.write(data)
    logger.debug(filepath)
    return filepath
