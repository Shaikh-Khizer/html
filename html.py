#!/usr/bin/env python3
"""
HTML encoding/decoding tool for the command line.

Supports:
  - Basic encoding of &, <, >, ", '
  - Full encoding of all characters to numeric HTML entities (&#x;)
  - Decoding of HTML entities (named and numeric)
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
"""

import argparse
import sys
import html

# ----------------------------------------------------------------------
# Core transformation functions
# ----------------------------------------------------------------------

def encode_once(text: str, full: bool = False) -> str:
    """
    Apply a single HTML encoding pass.
    - If full is True, every character is replaced by its numeric entity.
    - Otherwise, only the five special characters are replaced.
    """
    if full:
        # Encode all characters, including letters, digits, etc.
        return ''.join(f'&#{ord(c)};' for c in text)
    else:
        # Encode only the standard HTML special characters.
        # Order matters: '&' must be replaced first to avoid double‑encoding.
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


def decode_once(text: str) -> str:
    """Apply a single HTML decoding pass."""
    return html.unescape(text)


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
                print(f"Smart decode: converged after {i} iterations.",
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
    Read input from STDIN if it is piped (non‑terminal), otherwise
    use the command‑line argument.
    """
    # sys.stdin.isatty() is False when data is piped in
    if not sys.stdin.isatty():
        # Read everything from STDIN (preserve newlines, etc.)
        return sys.stdin.read()
    elif args_text is not None:
        return args_text
    else:
        # No input available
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
                            help='Decode HTML entities (default if no mode given)')
    mode_group.add_argument('-s', '--smart', action='store_true',
                            help='Smart decode: repeatedly decode until no change (max 10 iterations)')

    # Additional options
    parser.add_argument('-t', '--iterations', type=int, default=1,
                        help='Number of encoding/decoding passes (default: 1). '
                             'Valid only with -e or -d.')
    parser.add_argument('-full', action='store_true',
                        help='Encode ALL characters to numeric entities. Valid only with -e.')
    parser.add_argument('-v', '--verbose', action='store_true',
                        help='Print progress information to stderr.')
    parser.add_argument('text', nargs='?', default=None,
                        help='Input string (if not provided via STDIN).')

    args = parser.parse_args()

    # --- Determine effective mode -------------------------------------------
    # Default mode is decode if none of -e/-d/-s is set
    if not (args.encode or args.decode or args.smart):
        args.decode = True   # default to decode
        if args.verbose:
            print("No mode specified, defaulting to -d (decode).", file=sys.stderr)

    # --- Argument validation ------------------------------------------------
    if args.full and not args.encode:
        parser.error("-full can only be used together with -e (encoding mode).")

    if args.smart and args.iterations != 1:
        parser.error("-s (smart decode) does not accept -t; it uses its own iteration limit (10).")

    if args.iterations < 1:
        parser.error("-t must be a positive integer.")

    # --- Obtain input text --------------------------------------------------
    try:
        input_text = get_input_text(args.text)
    except ValueError as e:
        # Show a clear error message and exit
        print(f"Error: {e}", file=sys.stderr)
        print("Usage example: echo '<text>' | %s -e" % sys.argv[0], file=sys.stderr)
        print("Or: %s 'your text here'" % sys.argv[0], file=sys.stderr)
        sys.exit(1)

    # --- Process according to selected mode ---------------------------------
    result = input_text

    try:
        if args.encode:
            if args.verbose:
                print(f"Encoding mode, {args.iterations} iteration(s), full={args.full}",
                      file=sys.stderr)
            for i in range(args.iterations):
                result = encode_once(result, full=args.full)
                if args.verbose:
                    print(f"  Pass {i+1}: length {len(result)}", file=sys.stderr)

        elif args.decode:
            if args.verbose:
                print(f"Decoding mode, {args.iterations} iteration(s)", file=sys.stderr)
            for i in range(args.iterations):
                result = decode_once(result)
                if args.verbose:
                    print(f"  Pass {i+1}: length {len(result)}", file=sys.stderr)

        elif args.smart:
            if args.verbose:
                print("Smart decode mode", file=sys.stderr)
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
        # Handle Ctrl+C gracefully
        print("\n[Interrupted] Exiting...", file=sys.stderr)
        sys.exit(130)   # Standard exit code for SIGINT
