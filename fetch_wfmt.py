#!/usr/bin/env python
# -*- coding: utf-8 -*-

import datetime as dt
from numbers import Number
import random
import time
import sys

from seleniumbase import Driver

# same as ISO 8601
STD_DATE_FMT  = '%Y-%m-%d'
STD_TIME_FMT  = '%H:%M:%S'
STD_TIME_FMT2 = '%H:%M'

def str2date(datestr: str, fmt: str = STD_DATE_FMT) -> dt.date:
    """Convert string to ``dt.date`` object (default format: Y-m-d)
    """
    if not str:
        return None
    return dt.datetime.strptime(datestr, fmt).date()

def date2str(date: dt.date, fmt: str = STD_DATE_FMT) -> str:
    """Return string representation of date 
    :param date: dt.date object
    :param fmt: [optional] defaults to Y-m-d
    :return: string
    """
    return date.strftime(fmt)

def typecast(val: str) -> str | Number | bool:
    """Simple logic for casting a string value to the appropriate type; usable for
    parameters coming from a program command line or HTML form
    """
    if val.isdecimal():
        return int(val)
    if val.isnumeric():
        return float(val)
    if val.lower() in ['false', 'f', 'no', 'n']:
        return False
    if val.lower() in ['true', 't', 'yes', 'y']:
        return True
    if val.lower() in ['null', 'none', 'nil']:
        return None
    return val if len(val) > 0 else None

def parse_argv(argv: list[str]) -> tuple[list, dict]:
    """Takes a list of arguments (typically a slice of sys.argv), which may be a
    combination of bare agruments or kwargs-style constructions (e.g. "key=value") and
    returns a tuple of ``args`` and ``kwargs``.  For both ``args`` and ``kwargs``, we
    attempt to cast the value to the proper type (e.g. int, float, bool, or None).
    """
    args = []
    kwargs = {}
    args_done = False
    for arg in argv:
        if not args_done:
            if '=' not in arg:
                args.append(typecast(arg))
                continue
            else:
                args_done = True
        kw, val = arg.split('=', 1)
        kwargs[kw] = typecast(val)

    return args, kwargs

########
# main #
########

SLEEP_MIN = 1.0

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
    start = str2date(kwargs.pop('start'))
    if not start:
        raise RuntimeError("Start date must be specified")
    end = str2date(kwargs.pop('end'))
    if not end or end < start:
        raise RuntimeError("Bad end date specified")
    verbose = kwargs.pop('verbose', False)

    driver = Driver(uc=True, headless=True)
    
    day = start
    oneday = dt.timedelta(days=1)
    while day <= end:
        pldate = date2str(day, '%m/%d/%Y')
        url = f'https://www.wfmt.com/schedule/?pldate={pldate}'
        filename = f'{date2str(day)}.html'
        if verbose:
            print(f"Fetching url: {url}...", end='', flush=True)
        driver.get(url)
        with open(filename, 'w') as f:
            nbytes = f.write(driver.page_source)
        if verbose:
            print(f"{nbytes} bytes written")
        sleep_rnd()
        day += oneday

    driver.quit()
    return 0

if __name__ == '__main__':
    sys.exit(main())
