import curses
from curses import wrapper
import time
import random


def load_text_from_file(filename):
    with open(filename, 'r') as file:
        lines = file.read().splitlines()
        # Return a random selection of lines joined together to make a paragraph
        return " ".join(random.sample(lines, k=min(len(lines), 5)))

def start_screen(stdscr):
    stdscr.clear()
    stdscr.addstr("Welcome to the Speed Typing Test!")
    stdscr.addstr("\nPress any key to begin.")
    stdscr.refresh()
    stdscr.getkey()

def display_text(stdscr, target, current, wpm=0, time_left=0):
    # Get screen dimensions
    height, width = stdscr.getmaxyx()
    
    # Display stats at the top
    stdscr.addstr(0, 0, f"WPM: {wpm} | Time left: {time_left}")

    # Determine which part of the text to display based on current position
    current_pos = len(current)
    current_line_in_target = current_pos // (width - 1)
    
    # Display two lines of text, scrolling as needed
    for line_num in range(2):
        display_line = current_line_in_target + line_num
        start = display_line * (width - 1)
        end = start + (width - 1)
        line_of_text = target[start:end]

        # Don't try to write past the screen height
        if line_num + 2 >= height:
            break

        for i, char in enumerate(line_of_text):
            char_pos_global = start + i
            color = curses.color_pair(3) # Default color for untyped text
            if char_pos_global < current_pos:
                color = curses.color_pair(1) if current[char_pos_global] == char else curses.color_pair(2)
            elif char_pos_global == current_pos:
                color = curses.color_pair(4) # Cursor highlight
            stdscr.addstr(line_num + 2, i, char, color)

def wpm_test(stdscr):
    target_text = load_text_from_file("text.txt")
    current_text = []
    start_time = time.time()
    test_duration = 30 # Test duration in seconds. Change this to 60 for a full minute.

    stdscr.nodelay(True)

    while True:
        time_elapsed = time.time() - start_time
        time_left = max(0, int(test_duration - time_elapsed))

        if time_elapsed >= test_duration:
            stdscr.nodelay(False) # Stop listening for keys
            break

        # Calculate WPM
        wpm = 0
        if time_elapsed > 0:
            # A "word" is defined as 5 characters, including spaces
            wpm = round((len(current_text) / 5) / (time_elapsed / 60))

        stdscr.clear()
        display_text(stdscr, target_text, current_text, wpm, time_left)
        stdscr.refresh()

        try:
            key = stdscr.getkey()
        except curses.error:
            # No key was pressed, just continue the loop
            continue

        if ord(key) == 27: # ESC key
            stdscr.nodelay(False)
            break

        if key in ("KEY_BACKSPACE", '\b', "\x7f"):
            if len(current_text) > 0:
                current_text.pop()
        # Only append if it's a valid character and we haven't finished the text
        elif len(key) == 1 and len(current_text) < len(target_text):
            current_text.append(key)
    
    # After the loop, show the results
    # Calculate accuracy
    correct_chars = 0
    for i, char in enumerate(current_text):
        if char == target_text[i]:
            correct_chars += 1
    accuracy = (correct_chars / len(current_text) * 100) if len(current_text) > 0 else 0

    stdscr.addstr(4, 0, f"Test Complete! Final WPM: {wpm}, Accuracy: {accuracy:.2f}%")
    stdscr.addstr(5, 0, "Press any key to try again, or ESC to exit.")
    key = stdscr.getkey()
    if ord(key) == 27:
        return False # Signal to exit
    return True # Signal to continue

def main(stdscr):
    curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_RED, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_WHITE, curses.COLOR_BLACK)
    curses.init_pair(4, curses.COLOR_BLACK, curses.COLOR_WHITE) # For the cursor highlight

    start_screen(stdscr)
    
    while True:
        if not wpm_test(stdscr):
            break

wrapper(main)