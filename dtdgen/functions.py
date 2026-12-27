"""Internal functions"""
import re
from importlib.metadata import PackageNotFoundError, version


def fmt2(i: int) -> str:
    """Returns the last two characters of a zero-padded integer string"""
    return ("0" + str(i))[-2:]


def escape(s: str) -> str:
    """Escapes special characters in a String value.
    Returns the XML representation of the string.

    This static method converts a Unicode string to a string containing
    only ASCII characters, in which non-ASCII characters are represented
    by the usual XML/HTML escape conventions (for example, "&lt;" becomes
    "&amp;lt;").

    Note: if the input consists solely of ASCII or Latin-1 characters,
    the output will be equally valid in XML and HTML. Otherwise it will be valid
    only in XML.
    """
    outstr = ""

    for c in s:
        match c:
            case '<':
                outstr += '&lt;'
            case '>':
                outstr += '&gt;'
            case '&':
                outstr += '&amp;'
            case '\"':
                outstr += '&#34;'
            case '\'':
                outstr += '&#39;'
            case _ if chr(0x1f) < c < chr(0x7f):
                outstr += c
            case _:
                outstr += "&#" + fmt2(ord(c)) + ";"
        pass
    return outstr


# XML 1.1 productions [4] and [4a]: https://www.w3.org/TR/xml11/#NT-NameStartChar
_NAME_START_CHAR = (
    r":A-Z_a-z\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u02FF"
    r"\u0370-\u037D\u037F-\u1FFF\u200C-\u200D\u2070-\u218F"
    r"\u2C00-\u2FEF\u3001-\uD7FF\uF900-\uFDCF\uFDF0-\uFFFD"
    r"\U00010000-\U000EFFFF"
)
_NAME_CHAR = _NAME_START_CHAR + r"\-.0-9\u00B7\u0300-\u036F\u203F-\u2040"
_NAME = re.compile(f"[{_NAME_START_CHAR}][{_NAME_CHAR}]*")
_NMTOKEN = re.compile(f"[{_NAME_CHAR}]+")


def is_valid_nmtoken(s: str) -> bool:
    """Test whether a string is an XML NMTOKEN."""
    return _NMTOKEN.fullmatch(s) is not None


def is_valid_name(s: str) -> bool:
    """Test whether a string is an XML name."""
    return _NAME.fullmatch(s) is not None


def get_version():
    try:
        return version('pydtdgen')
    except PackageNotFoundError:
        return None
