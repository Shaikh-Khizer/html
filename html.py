#!/usr/bin/env python3
"""
Professional HTML encoding/decoding tool for the command line.

Supports:
  - Basic encoding of &, <, >, ", '
  - Full encoding of all characters to numeric HTML entities (&#x;)
  - Unicode escape encoding: < > " ' & → \\uXXXX  (use -u)
  - Decoding of HTML entities (named and numeric) and \\uXXXX sequences
  - Multiple encoding/decoding iterations
  - Smart decoding that automatically repeats until no changes
  - Input from STDIN or command-line argument
  - Default mode: decode if no mode flag is given
  - Verbose output for debugging

Examples:
  echo "<script>" | htmltool.py -e
  echo "&amp;amp;" | htmltool.py -d -t 2
  echo "&amp;amp;amp;" | htmltool.py -s
  htmltool.py -e -full -t 2 "hello"
  htmltool.py -v -s "&lt;&lt;Hello&gt;&gt;"
  htmltool.py "&lt;div&gt;"                     # default decode
  echo "<h1>khizer</h1>" | htmltool.py -e -u   # unicode escape mode
  echo "\\u003ch1\\u003ekhizer\\u003c/h1\\u003e" | htmltool.py -d
"""

import argparse
import sys
import html
import re
import codecs

# ----------------------------------------------------------------------
# Core transformation functions
# ----------------------------------------------------------------------

def encode_once(text: str, full: bool = False, unicode_escape: bool = False) -> str:
    """
    Apply a single HTML encoding pass.
    - If unicode_escape is True, special HTML characters are replaced with
      \\uXXXX sequences (e.g. < → \\u003c).
    - If full is True, every character is replaced by its numeric entity.
    - Otherwise, only the five special characters are replaced with named/numeric entities.
    """
    if unicode_escape:
        # Encode the five special HTML characters as \\uXXXX sequences.
        # All other characters are left as-is.
        replacements = [
            ('&', '\\u0026'),
            ('<', '\\u003c'),
            ('>', '\\u003e'),
            ('"', '\\u0022'),
            ("'", '\\u0027'),
        ]
        # '&' must go first to avoid double-encoding
        for old, new in replacements:
            text = text.replace(old, new)
        return text
    elif full:
        # Encode ALL characters, including letters, digits, etc.
        return ''.join(f'&#{ord(c)};' for c in text)
    else:
        # Encode only the standard HTML special characters.
        # Order matters: '&' must be replaced first to avoid double-encoding.
        replacements = [
            ('&', '&amp;'),
            ('<', '&lt;'),
            ('>', '&gt;'),
            ('"', '&quot;'),
            ("'", '&#39;')
        ]
        for old, new in replacements:
            text = text.replace(old, new)
        return text


def decode_unicode_escapes(text: str) -> str:
    r"""
    Decode \uXXXX escape sequences in a string.
    Handles both \\u003c (raw backslash) and actual escape sequences.
    """
    # Match \uXXXX (case-insensitive hex)
    return re.sub(
        r'\\[uU]([0-9a-fA-F]{4})',
        lambda m: chr(int(m.group(1), 16)),
        text
    )


def decode_once(text: str) -> str:
    """
    Apply a single decoding pass.
    Decodes both HTML entities (&amp; &#39; etc.) and \\uXXXX sequences.
    """
    text = decode_unicode_escapes(text)
    text = html.unescape(text)
    return text


def smart_decode(text: str, max_iter: int = 10, verbose: bool = False) -> str:
    """
    Repeatedly decode the input until no further changes occur or
    the maximum number of iterations is reached.
    """
    current = text
    for i in range(max_iter):
        decoded = decode_once(current)
        if decoded == current:
            if verbose:
                print(f"Smart decode: converged after {i} iteration(s).",
                      file=sys.stderr)
            break
        current = decoded
        if verbose:
            print(f"Smart decode: iteration {i+1} -> length {len(decoded)}",
                  file=sys.stderr)
    else:
        if verbose:
            print(f"Smart decode: reached max iterations ({max_iter}).",
                  file=sys.stderr)
    return current


# ----------------------------------------------------------------------
# Input handling
# ----------------------------------------------------------------------

def get_input_text(args_text: str) -> str:
    """
    Read input from STDIN if it is piped (non-terminal), otherwise
    use the command-line argument.
    """
    if not sys.stdin.isatty():
        return sys.stdin.read()
    elif args_text is not None:
        return args_text
    else:
        raise ValueError("No input provided. Use STDIN or pass a string argument.")


# ----------------------------------------------------------------------
# Main CLI
# ----------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="HTML encode / decode tool for the command line.",
        epilog="",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    # Mode selection (no longer required; default = decode)
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument('-e', '--encode', action='store_true',
                            help='Encode input (special characters only)')
    mode_group.add_argument('-d', '--decode', action='store_true',
                            help='Decode HTML entities and \\uXXXX sequences (default if no mode given)')
    mode_group.add_argument('-s', '--smart', action='store_true',
                            help='Smart decode: repeatedly decode until no change (max 10 iterations)')

    # Additional options
    parser.add_argument('-t', '--iterations', type=int, default=1,
                        help='Number of encoding/decoding passes (default: 1). '
                             'Valid only with -e or -d.')
    parser.add_argument('-full', action='store_true',
                        help='Encode ALL characters to numeric entities. Valid only with -e.')
    parser.add_argument('-u', '--unicode', action='store_true',
                        help=r'Encode special HTML chars as \uXXXX sequences '
                             r'(e.g. < → \u003c). Valid only with -e.')
    parser.add_argument('-v', '--verbose', action='store_true',
                        help='Print progress information to stderr.')
    parser.add_argument('text', nargs='?', default=None,
                        help='Input string (if not provided via STDIN).')

    args = parser.parse_args()

    # --- Determine effective mode -------------------------------------------
    if not (args.encode or args.decode or args.smart):
        args.decode = True
        if args.verbose:
            print("No mode specified, defaulting to -d (decode).", file=sys.stderr)

    # --- Argument validation ------------------------------------------------
    if args.full and not args.encode:
        parser.error("-full can only be used together with -e (encoding mode).")

    if args.unicode and not args.encode:
        parser.error("-u/--unicode can only be used together with -e (encoding mode).")

    if args.full and args.unicode:
        parser.error("-full and -u/--unicode are mutually exclusive.")

    if args.smart and args.iterations != 1:
        parser.error("-s (smart decode) does not accept -t; it uses its own iteration limit (10).")

    if args.iterations < 1:
        parser.error("-t must be a positive integer.")

    # --- Obtain input text --------------------------------------------------
    try:
        input_text = get_input_text(args.text)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        print("Usage example: echo '<text>' | %s -e" % sys.argv[0], file=sys.stderr)
        print("Or: %s 'your text here'" % sys.argv[0], file=sys.stderr)
        sys.exit(1)

    # --- Process according to selected mode ---------------------------------
    result = input_text

    try:
        if args.encode:
            if args.verbose:
                mode_label = "unicode-escape" if args.unicode else ("full" if args.full else "basic")
                print(f"Encoding mode: {mode_label}, {args.iterations} iteration(s)",
                      file=sys.stderr)
            for i in range(args.iterations):
                result = encode_once(result, full=args.full, unicode_escape=args.unicode)
                if args.verbose:
                    print(f"  Pass {i+1}: length {len(result)}", file=sys.stderr)

        elif args.decode:
            if args.verbose:
                print(f"Decoding mode (HTML entities + \\uXXXX), {args.iterations} iteration(s)",
                      file=sys.stderr)
            for i in range(args.iterations):
                result = decode_once(result)
                if args.verbose:
                    print(f"  Pass {i+1}: length {len(result)}", file=sys.stderr)

        elif args.smart:
            if args.verbose:
                print("Smart decode mode (HTML entities + \\uXXXX)", file=sys.stderr)
            result = smart_decode(result, max_iter=10, verbose=args.verbose)

    except Exception as e:
        print(f"Error during processing: {e}", file=sys.stderr)
        sys.exit(1)

    # --- Output -------------------------------------------------------------
    sys.stdout.write(result)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n[Interrupted] Exiting...", file=sys.stderr)
        sys.exit(130)
