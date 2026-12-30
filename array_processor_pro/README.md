# ۰۱ · پردازش آرایه

برنامه از ۱۰۰ عدد تصادفی بین ۱ تا ۱۰۰، ۹۸ میانگین سه‌تایی می‌سازد. با ورودی نمونهٔ `[10, 20, 30, 40]` نتیجه `[20, 30]` است. در پوشهٔ همین تمرین، `py main.py` را برای خروجی ترمینال یا `py app.py` را برای پنجرهٔ گرافیکی اجرا کنید.

<details>
<summary>English guide</summary>

# DEV LAB — Exercise 01: Array Processor

A Python implementation of the assignment with a dark-purple desktop interface and a terminal mode.

## What the program does

1. Generates an array containing exactly 100 random integers.
2. Starts at index 0 and takes 3 consecutive elements.
3. Calculates their arithmetic mean and stores it in a second array.
4. Moves forward by one index and repeats until the end.
5. Displays the original array, all calculated means, and calculation details.

Because the windows overlap, the result contains `100 - 3 + 1 = 98` averages.

## Requirements

- Python 3.10+
- Tkinter (usually included with Python; some Linux installations package it separately)
- No third-party Python packages

## Run the graphical application

```bash
python app.py
```

## Run in the terminal

```bash
python main.py
python main.py --seed 42
```

The optional seed makes random data reproducible.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Features

- Dark-purple desktop UI designed for this array-processing task.
- Full display of the 100 input values and 98 output averages.
- Calculation inspector showing the first three actual windows.
- Generate and process a new random array.
- Optional seed for repeatable runs.
- Export all window calculations to CSV.
- Copy both arrays and the calculated results.

## Project structure

```text
array_processor_pro/
├── app.py
├── main.py
├── README.md
├── .gitignore
└── tests/
    └── test_main.py
```

## Algorithm explanation

For each valid starting index `i`, the program reads:

`numbers[i]`, `numbers[i + 1]`, `numbers[i + 2]`

It adds these three values and divides by 3. The next iteration increments `i` by one, so two values are shared by adjacent windows.

For 100 input values, the last valid starting index is 97. Therefore, valid start indexes are 0 through 97, producing 98 results.

The core functions are in `main.py`; the GUI is in `app.py`. Both the terminal and graphical interfaces use the same tested calculation functions.

</details>

---

[فهرست تمرین‌ها](../README.md) · [نمونه‌های اجرا](../docs/examples.md) · [منطق برنامه‌ها](../docs/design.md) · [راهنمای آزمون](../docs/testing.md)
