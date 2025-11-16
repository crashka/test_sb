#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Special script for downloading WFMT playlists using SeleniumBase.  LATER, integrate as
an alternate download mechanism (configurable by station)!!!
"""

from numbers import Number
from datetime import datetime, timedelta
import random
import json
import time
import sys

from seleniumbase import Driver

from cm.utils import str2date, date2str

########
# main #
########

from ckautils import typecast, parse_argv

SLEEP_MIN = 1.0
STATUS_OK = "ok"
TS_FMT    = '%Y%m%d_%H%M%S'

def sleep_rnd() -> None:
    """Sleep for a random amount of time, greater than ``SLEEP_MIN``.
    """
    time.sleep(SLEEP_MIN + random.random() / 2.0)

def main() -> int:
    """Fetch playlists for WFMT (hardwired URL for now).

    Usage::

      python -m fetch_wfmt [start=<start_date>] [end=<end_date>] [verbose=<bool>]
    """
    verbose = False
    start = None
    end = None

    args, kwargs = parse_argv(sys.argv[1:])
    if len(args) > 0:
        args_str = ' '.join(str(arg) for arg in args)
        raise RuntimeError("Unexpected argument(s): " + args_str)
    start = str2date(kwargs.pop('start', None))
    if not start:
        raise RuntimeError("Start date must be specified")
    end = str2date(kwargs.pop('end', None))
    if not end:
        end = start
    elif end < start:
        raise RuntimeError("End date must be after start date")
    verbose = kwargs.pop('verbose', False)

    driver = Driver(uc=True, headless=True)

    playlists_info = {}
    ts = datetime.now().strftime(TS_FMT)
    playlists_file = f"WFMT_playlists-{ts}.json"
    day = start
    oneday = timedelta(days=1)
    while day <= end:
        pldate = date2str(day, '%m/%d/%Y')
        url = f'https://www.wfmt.com/schedule/?pldate={pldate}'
        datestr = date2str(day)
        filename = f'{datestr}.html'
        if verbose:
            print(f"Fetching url: {url}...", end='', flush=True)
        driver.get(url)
        with open(filename, 'w') as f:
            nbytes = f.write(driver.page_source)
        if verbose:
            print(f"{nbytes} bytes written")
        playlists_info[datestr] = {
            "file":   filename,
            "size":   nbytes,
            "status": STATUS_OK
        }
        sleep_rnd()
        day += oneday

    driver.quit()
    with open(playlists_file, 'w') as f:
        json.dump(playlists_info, f, indent=2)
    return 0

if __name__ == '__main__':
    sys.exit(main())
