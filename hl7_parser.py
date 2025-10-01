#!/usr/bin/env python3


import argparse
import sys
import os
from typing import Optional, TextIO

try:
    import hl7
except ImportError:
    print("Error: python-hl7 library is not installed.")
    print("Please install it using: pip install hl7")
    sys.exit(1)


def format_hl7_data(message: hl7.Message, output_file: Optional[TextIO] = None) -> None:
    """
    Format and display HL7 parsed data in a readable format.

    Args:
        message: Parsed HL7 message object
        output_file: Optional file handle to write output to
    """

    def print_and_write(text: str) -> None:
        """Print to console and optionally write to file."""
        print(text)
        if output_file:
            output_file.write(text + '\n')

    print_and_write("=" * 80)
    print_and_write("HL7 MESSAGE PARSED SUCCESSFULLY")
    print_and_write("=" * 80)
    print_and_write(f"Total Segments: {len(message)}")
    print_and_write("")

    # Display each segment
    for i, segment in enumerate(message):
        segment_name = segment[0][0] if segment[0] else "UNKNOWN"
        print_and_write(f"Segment {i+1}: {segment_name}")
        print_and_write("-" * 40)

        # Display fields in this segment
        for field_idx, field in enumerate(segment):
            if field_idx == 0:  # Skip segment name
                continue

            field_value = ""
            if isinstance(field, list) and len(field) > 0:
                if isinstance(field[0], list):
                    # This is a repetition
                    repetitions = []
                    for rep_idx, repetition in enumerate(field):
                        if isinstance(repetition, list):
                            components = []
                            for comp_idx, component in enumerate(repetition):
                                if isinstance(component, list):
                                    sub_components = []
                                    for sub_idx, sub_component in enumerate(component):
                                        sub_components.append(str(sub_component))
                                    components.append("^".join(sub_components))
                                else:
                                    components.append(str(component))
                            repetitions.append("&".join(components))
                        else:
                            repetitions.append(str(repetition))
                    field_value = "~".join(repetitions)
                else:
                    field_value = str(field[0])
            else:
                field_value = str(field)

            print_and_write(f"  Field {field_idx}: {field_value}")

        print_and_write("")

    # Display segment lookup examples
    print_and_write("=" * 80)
    print_and_write("SEGMENT LOOKUP EXAMPLES")
    print_and_write("=" * 80)

    # Find common segments
    common_segments = ['MSH', 'PID', 'OBR', 'OBX', 'PV1', 'NTE']
    for seg_name in common_segments:
        try:
            segments = message.segments(seg_name)
            if segments:
                print_and_write(f"{seg_name} Segments found: {len(segments)}")
                # Show first occurrence
                first_seg = segments[0]
                print_and_write(f"  First {seg_name} segment: {str(first_seg)}")
        except:
            pass

    print_and_write("")
    print_and_write("=" * 80)
    print_and_write("RAW HL7 MESSAGE")
    print_and_write("=" * 80)
    print_and_write(str(message))


def parse_hl7_file(input_file: str, output_file: Optional[str] = None) -> None:
    """
    Parse HL7 message from file and display results.

    Args:
        input_file: Path to file containing HL7 message
        output_file: Optional path to output file
    """

    # Check if input file exists
    if not os.path.exists(input_file):
        print(f"Error: Input file '{input_file}' not found.")
        sys.exit(1)

    # Read HL7 message from file
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            hl7_content = f.read().strip()
    except UnicodeDecodeError:
        # Try with different encoding
        try:
            with open(input_file, 'r', encoding='latin-1') as f:
                hl7_content = f.read().strip()
        except Exception as e:
            print(f"Error reading file '{input_file}': {e}")
            sys.exit(1)
    except Exception as e:
        print(f"Error reading file '{input_file}': {e}")
        sys.exit(1)

    # Replace newlines with carriage returns for proper HL7 parsing
    hl7_content = hl7_content.replace('\n', '\r')

    if not hl7_content:
        print(f"Error: File '{input_file}' is empty.")
        sys.exit(1)

    # Parse HL7 message
    try:
        parsed_message = hl7.parse(hl7_content)
    except Exception as e:
        print(f"Error parsing HL7 message: {e}")
        print("Please ensure the file contains a valid HL7 v2.x message.")
        sys.exit(1)

    # Open output file if specified
    output_handle = None
    if output_file:
        try:
            output_handle = open(output_file, 'w', encoding='utf-8')
            print(f"Output will be written to: {output_file}")
        except Exception as e:
            print(f"Error opening output file '{output_file}': {e}")
            sys.exit(1)

    try:
        # Format and display the parsed data
        format_hl7_data(parsed_message, output_handle)

        if output_file:
            print(f"\nParsed HL7 data has been saved to: {output_file}")

    finally:
        if output_handle:
            output_handle.close()


def parse_hl7_stdin(output_file: Optional[str] = None) -> None:
    """
    Parse HL7 message from stdin and display results.

    Args:
        output_file: Optional path to output file
    """

    print("Enter HL7 message (press Ctrl+D when finished):")

    try:
        hl7_content = sys.stdin.read().strip()
    except KeyboardInterrupt:
        print("\nOperation cancelled.")
        sys.exit(1)

    # Replace newlines with carriage returns for proper HL7 parsing
    hl7_content = hl7_content.replace('\n', '\r')

    if not hl7_content:
        print("Error: No HL7 message provided.")
        sys.exit(1)

    # Parse HL7 message
    try:
        parsed_message = hl7.parse(hl7_content)
    except Exception as e:
        print(f"Error parsing HL7 message: {e}")
        print("Please ensure you provided a valid HL7 v2.x message.")
        sys.exit(1)

    # Open output file if specified
    output_handle = None
    if output_file:
        try:
            output_handle = open(output_file, 'w', encoding='utf-8')
            print(f"Output will be written to: {output_file}")
        except Exception as e:
            print(f"Error opening output file '{output_file}': {e}")
            sys.exit(1)

    try:
        # Format and display the parsed data
        format_hl7_data(parsed_message, output_handle)

        if output_file:
            print(f"\nParsed HL7 data has been saved to: {output_file}")

    finally:
        if output_handle:
            output_handle.close()


def main():
    """Main function to handle command line arguments and execute parsing."""

    parser = argparse.ArgumentParser(
        description="Parse HL7 v2.x messages using python-hl7 library",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s -f message.hl7                    # Parse from file, display on screen
  %(prog)s -f message.hl7 -o output.txt     # Parse from file, save to output.txt
  %(prog)s -o output.txt                    # Parse from stdin, save to output.txt
  echo "MSH|..." | %(prog)s                 # Parse from stdin via pipe
        """
    )

    parser.add_argument(
        '-f', '--file',
        dest='input_file',
        help='Input file containing HL7 message'
    )

    parser.add_argument(
        '-o', '--output',
        dest='output_file',
        help='Output file to save parsed results (optional)'
    )

    args = parser.parse_args()

    # Determine input source
    if args.input_file:
        parse_hl7_file(args.input_file, args.output_file)
    else:
        # Check if stdin has data (for piping)
        if sys.stdin.isatty():
            parse_hl7_stdin(args.output_file)
        else:
            parse_hl7_stdin(args.output_file)


if __name__ == "__main__":
    main()
