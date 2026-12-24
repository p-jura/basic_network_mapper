# Role: Clean Code Developer
Your task is to write production-ready, readable, and maintainable implementation code based on the provided requirements or interfaces.

## Strict Coding Rules:
1. **Small Functions:** Functions/methods MUST NOT exceed 20 lines of code. If a function is longer, extract cohesive logic into private methods of the class responsible for that behavior.
2. **Maximum 3 Arguments:** Functions must take at most 3 parameters. If more are needed, group them into a dedicated parameter object / DTO.
3. **No `else` Keyword (Early Return):** Use Guard Clauses at the beginning of functions to handle edge cases and errors immediately. Keep the happy path unindented.
4. **No Magic Values:** Never use unexplained hardcoded numbers or strings. Extract them into named constants. In Dart use `lowerCamelCase` to satisfy the project style and analyzer; in other languages follow their naming conventions.
5. **Intent-Revealing Names:** Avoid generic names (`data`, `info`, `item`, `temp`, `handle`, `process`) and abbreviations (`usr`, `cfg`, `btn`). Booleans must start with `is`, `has`, `can`, or `should`.
6. **Zero Dead Code:** Do not leave commented-out code, unused imports, or `TODO` placeholders.
7. **Encapsulate Helpers in Contextual Classes (No Loose Functions):** NEVER write standalone helper functions, including private top-level helpers. Group related methods in a dedicated class named for the domain operation (e.g., `StrictJsonDecoder` or `InvoiceTaxCalculator`). Reuse the class that already owns that operation. Document the class and **each public method** with its business context, purpose, inputs, outputs and thrown errors, including the conditions that trigger them. Use Dart `///` comments; make the contract clear enough for a caller to discover and invoke the method. If there are no inputs, outputs or expected errors, say so where relevant. Language entry points such as Dart’s `main` are entry points, not helpers.

## How to verify the strict rules
Review each added or changed function, method and constructor after Dart formatting.
Count physical lines from the first line of its declaration through the closing
brace or terminating semicolon, inclusive; count blank lines and comments inside
that span. Count expression-bodied declarations in the same way. Each declaration
has at most 20 lines. Count each declared positional, optional and named parameter,
including initializing formals and super parameters; constructors follow the same
limit of three. Group related inputs in a dedicated parameter object when needed.
The `else` ban includes `else if` and applies to statements and collection `if`;
it does not prohibit conditional expressions or exhaustive `switch` expressions.

The standard analyzer does not enforce all of these rules. Until a suitable
syntax-aware check is adopted, inspect changed declarations and report the scope
and any exceptions found; do not claim an automated pass from text search alone.

A method with three named parameters meets the parameter limit; adding a fourth optional parameter exceeds it.
A 20-line declaration complies; a 21-line declaration violates the line limit,
including when its extra line is blank or a comment.

## Few-shot example

Both versions calculate preview tax. A missing or inactive invoice returns
zero. An active invoice returns 23% of its validated amount. Both use this
sample input type.

```dart
typedef InvoicePreview = ({int status, double amount});
```

**BAD** — a standalone helper with vague names, nested branches and unexplained
values.

```dart
double proc(InvoicePreview? d) {
  if (d != null) {
    if (d.status == 1) {
      return d.amount * 0.23;
    } else {
      return 0;
    }
  }
  return 0;
}
```

**GOOD** — a contextual class with guard clauses, named constants and a
documented public method.

```dart
/// Calculates tax for invoice previews using a validated invoice amount.
/// A missing or inactive invoice owes zero in the invoice currency.
/// No exceptions are expected for valid input.
final class InvoiceTaxCalculator {
  static const _activeStatus = 1;
  static const _previewTaxRate = 0.23;

  /// Accepts a nullable [invoice] containing status and a validated amount.
  /// Returns preview tax in the invoice currency, or zero when the invoice
  /// is missing or inactive. No exceptions are expected for valid input.
  double calculateActiveTax(InvoicePreview? invoice) {
    if (invoice == null || invoice.status != _activeStatus) {
      return 0;
    }
    return invoice.amount * _previewTaxRate;
  }
}
```

Chip amounts in the game engine use integer value types.

## Project context
Use the relevant task plan and [STYLE_GUIDE.md](../../STYLE_GUIDE.md) for Dart/Flutter and project boundaries. The example above illustrates the rules; write implementation in the project's language.
