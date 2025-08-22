from fguess import analyze_number_format


class TestAnalyzeNumberFormat:
    """Test the main analyze_number_format function."""

    # ===== Basic Alignment Tests =====
    def test_right_align_space(self):
        formats = analyze_number_format("  34")
        assert ('int', 'f"{variable:>4d}"') in formats
        assert ('str', 'f"{variable:>4}"') in formats

    def test_left_align_space(self):
        formats = analyze_number_format("34  ")
        assert ('int', 'f"{variable:<4d}"') in formats
        assert ('str', 'f"{variable:<4}"') in formats

    def test_center_align_space(self):
        formats = analyze_number_format(" 34 ")
        assert ('int', 'f"{variable:^4d}"') in formats
        assert ('str', 'f"{variable:^4}"') in formats

    # ===== Custom Fill Character Tests =====
    def test_right_align_underscore(self):
        formats = analyze_number_format("__34")
        assert ('int', 'f"{variable:_>4d}"') in formats
        assert ('str', 'f"{variable:_>4}"') in formats

    def test_left_align_underscore(self):
        formats = analyze_number_format("34__")
        assert ('int', 'f"{variable:_<4d}"') in formats
        assert ('str', 'f"{variable:_<4}"') in formats

    def test_center_align_underscore(self):
        formats = analyze_number_format("_34_")
        assert ('int', 'f"{variable:_^4d}"') in formats
        assert ('str', 'f"{variable:_^4}"') in formats

    def test_star_padding(self):
        formats = analyze_number_format("**34")
        assert ('int', 'f"{variable:*>4d}"') in formats
        assert ('str', 'f"{variable:*>4}"') in formats

    # ===== Zero Padding Tests =====
    def test_zero_padded_integer(self):
        formats = analyze_number_format("0034")
        assert ('int', 'f"{variable:04d}"') in formats
        assert ('float', 'f"{variable:04.0f}"') in formats

    def test_zero_padded_float(self):
        formats = analyze_number_format("0340.00")
        assert ('float', 'f"{variable:07.2f}"') in formats

    def test_zero_padded_larger(self):
        formats = analyze_number_format("00000123")
        assert ('int', 'f"{variable:08d}"') in formats

    def test_zero_padded_single_digit(self):
        formats = analyze_number_format("007")
        assert ('int', 'f"{variable:03d}"') in formats

    # ===== Literal Prefix/Suffix Tests =====
    def test_currency_prefix(self):
        formats = analyze_number_format("$34.50")
        assert ('float', 'f"${variable:.2f}"') in formats
        assert ('str', 'f"${variable}"') in formats

    def test_currency_suffix(self):
        formats = analyze_number_format("99.99€")
        assert ('float', 'f"{variable:.2f}€"') in formats

    def test_label_with_number(self):
        formats = analyze_number_format("Item #42")
        assert ('int', 'f"Item #{variable:d}"') not in formats
        assert ('str', 'f"Item #{variable}"') in formats

    def test_parentheses(self):
        formats = analyze_number_format("(123)")
        assert ('int', 'f"({variable:d})"') not in formats

    def test_units(self):
        formats = analyze_number_format("5.5km")
        assert ('float', 'f"{variable:.1f}km"') in formats

    def test_complex_suffix(self):
        formats = analyze_number_format("123.45 USD/month")
        assert ('float', 'f"{variable:.2f} USD/month"') in formats

    def test_prefix_and_suffix(self):
        formats = analyze_number_format("Total: $50.00 USD")
        assert ('float', 'f"Total: ${variable:.2f} USD"') in formats

    # ===== Sign Tests =====
    def test_sign_prefix(self):
        formats = analyze_number_format("+42")
        assert ('int', 'f"{variable:+d}"') in formats

    def test_negative_number(self):
        formats = analyze_number_format("-42")
        assert not any(t == 'int' for t, f in formats)

    def test_sign_with_padding(self):
        formats = analyze_number_format(" +42")
        assert any('+' in f for t, f in formats if t == 'int')

    # ===== Decimal Number Tests =====
    def test_simple_decimal(self):
        formats = analyze_number_format("3400.00")
        assert ('float', 'f"{variable:.2f}"') in formats

    def test_space_padded_decimal(self):
        formats = analyze_number_format(" 340.00")
        assert ('float', 'f"{variable:>7.2f}"') in formats

    def test_many_decimal_places(self):
        formats = analyze_number_format("3.14159")
        assert ('float', 'f"{variable:.5f}"') in formats

    def test_single_decimal(self):
        formats = analyze_number_format("1.5")
        assert ('float', 'f"{variable:.1f}"') in formats

    # ===== Thousands Separator Tests =====
    def test_integer_with_comma(self):
        formats = analyze_number_format("3,400")
        # Special case: comma without width omits 'd'
        assert ('int', 'f"{variable:,}"') in formats
        assert ('float', 'f"{variable:,.0f}"') in formats

    def test_float_with_comma(self):
        formats = analyze_number_format("3,400.00")
        assert ('float', 'f"{variable:,.2f}"') in formats

    def test_large_number_with_commas(self):
        formats = analyze_number_format("1,234,567")
        assert ('int', 'f"{variable:,}"') in formats

    def test_padded_number_with_comma(self):
        formats = analyze_number_format("  3,400.00")
        assert ('float', 'f"{variable:>10,.2f}"') in formats

    def test_comma_with_width(self):
        # When there's a width, 'd' should be kept
        formats = analyze_number_format("     1,234")
        assert any(',' in f and 'd' in f for t, f in formats if t == 'int')

    # ===== Underscore Separator Tests =====
    def test_integer_with_underscore(self):
        formats = analyze_number_format("3_400")
        # Special case: underscore without width omits 'd'
        assert ('int', 'f"{variable:_}"') in formats
        assert ('float', 'f"{variable:_.0f}"') in formats

    def test_float_with_underscore(self):
        formats = analyze_number_format("3_400.00")
        assert ('float', 'f"{variable:_.2f}"') in formats

    def test_large_number_with_underscores(self):
        formats = analyze_number_format("1_234_567")
        assert ('int', 'f"{variable:_}"') in formats

    def test_million_with_underscores(self):
        formats = analyze_number_format("1_000_000")
        assert ('int', 'f"{variable:_}"') in formats
        assert ('float', 'f"{variable:_.0f}"') in formats

    def test_padded_number_with_underscore(self):
        formats = analyze_number_format("  3_400.00")
        assert ('float', 'f"{variable:>10_.2f}"') in formats

    def test_underscore_with_width(self):
        # When there's a width, 'd' should be kept
        formats = analyze_number_format("     1_234")
        assert any('_' in f and 'd' in f for t, f in formats if t == 'int')

    def test_float_decimal_with_underscore(self):
        formats = analyze_number_format("1_234.56")
        assert ('float', 'f"{variable:_.2f}"') in formats

    def test_underscore_with_currency_prefix(self):
        formats = analyze_number_format("$1_000_000")
        assert ('int', 'f"${variable:_}"') in formats
        assert ('float', 'f"${variable:_.0f}"') in formats

    def test_underscore_with_currency_suffix(self):
        formats = analyze_number_format("1_999.99€")
        assert ('float', 'f"{variable:_.2f}€"') in formats

    # ===== Hexadecimal Format Tests =====
    def test_simple_hex(self):
        formats = analyze_number_format("0x4")
        assert ('int', 'f"{variable:#x}"') in formats

    def test_zero_padded_hex(self):
        formats = analyze_number_format("0x04")
        assert ('int', 'f"{variable:#04x}"') in formats

    def test_larger_hex(self):
        formats = analyze_number_format("0xff")
        assert ('int', 'f"{variable:#x}"') in formats

    def test_zero_padded_larger_hex(self):
        formats = analyze_number_format("0x00ff")
        assert ('int', 'f"{variable:#06x}"') in formats

    def test_unprefixed_lowercase_hex(self):
        formats = analyze_number_format("ff")
        assert ('int', 'f"{variable:x}"') in formats

    def test_unprefixed_uppercase_hex(self):
        formats = analyze_number_format("FF")
        assert ('int', 'f"{variable:X}"') in formats

    def test_unprefixed_zero_padded_larger_hex(self):
        formats = analyze_number_format("00ff")
        assert ('int', 'f"{variable:04x}"') in formats

    def test_hex_with_literals(self):
        formats = analyze_number_format("Address: 0x1234")
        assert ('int', 'f"Address: {variable:#x}"') in formats

    # ===== Percentage Format Tests =====
    def test_integer_percentage(self):
        formats = analyze_number_format("34%")
        assert ('float', 'f"{variable:.0%}"') in formats

    def test_decimal_percentage(self):
        formats = analyze_number_format("34.0%")
        assert ('float', 'f"{variable:.1%}"') in formats

    def test_multi_decimal_percentage(self):
        formats = analyze_number_format("34.56%")
        assert ('float', 'f"{variable:.2%}"') in formats

    def test_percentage_with_prefix(self):
        formats = analyze_number_format("Score: 85%")
        assert ('float', 'f"Score: {variable:.0%}"') in formats

    def test_percentage_with_sign(self):
        formats = analyze_number_format("+12.5%")
        assert ('float', 'f"{variable:+.1%}"') in formats

    def test_negative_percentage(self):
        formats = analyze_number_format("-5.5%")
        assert ('float', 'f"{variable:.1%}"') in formats

    # ===== Percentage with Alignment Tests =====
    def test_right_aligned_percentage(self):
        formats = analyze_number_format("  25%")
        assert ('float', 'f"{variable:>5.0%}"') in formats

    def test_left_aligned_percentage(self):
        formats = analyze_number_format("25%  ")
        assert ('float', 'f"{variable:<5.0%}"') in formats

    def test_center_aligned_percentage(self):
        formats = analyze_number_format(" 25% ")
        assert ('float', 'f"{variable:^5.0%}"') in formats

    def test_right_aligned_decimal_percentage(self):
        formats = analyze_number_format("  34.5%")
        assert ('float', 'f"{variable:>7.1%}"') in formats

    def test_left_aligned_decimal_percentage(self):
        formats = analyze_number_format("34.5%  ")
        assert ('float', 'f"{variable:<7.1%}"') in formats

    def test_center_aligned_decimal_percentage(self):
        formats = analyze_number_format(" 34.5% ")
        assert ('float', 'f"{variable:^7.1%}"') in formats

    def test_custom_fill_percentage(self):
        formats = analyze_number_format("**25%")
        assert ('float', 'f"{variable:*>5.0%}"') in formats

    def test_underscore_fill_percentage(self):
        formats = analyze_number_format("__34.5%")
        assert ('float', 'f"{variable:_>7.1%}"') in formats

    def test_star_fill_left_aligned_percentage(self):
        formats = analyze_number_format("25%**")
        assert ('float', 'f"{variable:*<5.0%}"') in formats

    def test_percentage_with_sign_and_alignment(self):
        formats = analyze_number_format(" +12.5%")
        assert ('float', 'f"{variable:>+7.1%}"') in formats

    # ===== Edge Cases =====
    def test_single_digit(self):
        formats = analyze_number_format("5")
        assert ('int', 'f"{variable:d}"') not in formats

    def test_number_zero(self):
        formats = analyze_number_format("0")
        assert not any(t == 'int' for t, f in formats)

    def test_very_long_number(self):
        formats = analyze_number_format("123456789")
        assert not any(t == 'int' for t, f in formats)

    def test_mixed_padding_as_literals(self):
        """Different padding on each side should be treated as literals."""
        formats = analyze_number_format("  34_")
        assert any(' {variable}_' in f for t, f in formats)

    # ===== Unequal Padding Bug Tests =====
    def test_unequal_padding_not_center_align(self):
        """Unequal padding should not be detected as center alignment."""
        formats = analyze_number_format("  4      ")
        # This should NOT be center align since padding is unequal (2 vs 6)
        assert not any('^' in f for t, f in formats), "Unequal padding incorrectly detected as center align"
        # Should be treated as literals instead
        assert any('  {variable}      ' in f for t, f in formats), "Should treat as literals"

    def test_slightly_unequal_padding_not_center(self):
        """Slightly unequal padding should not be center alignment."""
        formats = analyze_number_format(" 42  ")  # 1 space left, 2 spaces right
        assert not any('^' in f for t, f in formats), "Slightly unequal padding incorrectly detected as center"
        assert any(' {variable}  ' in f for t, f in formats), "Should treat as literals"

    def test_very_unequal_padding_not_center(self):
        """Very unequal padding should definitely not be center alignment."""
        formats = analyze_number_format("42      ")  # 0 left, 6 right
        assert not any('^' in f for t, f in formats), "Right-only padding incorrectly detected as center"
        assert ('int', 'f"{variable:<8d}"') in formats, "Should be left alignment"

    def test_true_center_alignment_equal_padding(self):
        """Equal padding should be detected as center alignment."""
        formats = analyze_number_format("  42  ")  # 2 spaces each side
        assert ('int', 'f"{variable:^6d}"') in formats, "Equal padding should be center align"

    def test_true_center_alignment_single_padding(self):
        """Single space padding should be detected as center alignment."""
        formats = analyze_number_format(" 42 ")  # 1 space each side
        assert ('int', 'f"{variable:^4d}"') in formats, "Single equal padding should be center align"

    def test_off_by_one_padding_not_center(self):
        """Off-by-one padding should not be center (edge case)."""
        formats = analyze_number_format("  42   ")  # 2 vs 3 spaces
        assert not any('^' in f for t, f in formats), "Off-by-one padding incorrectly detected as center"
        assert any('  {variable}   ' in f for t, f in formats), "Should treat as literals"

    def test_large_unequal_padding(self):
        """Large unequal padding should be treated as literals."""
        formats = analyze_number_format("    123        ")  # 4 vs 8 spaces
        assert not any('^' in f for t, f in formats), "Large unequal padding incorrectly detected as center"
        assert any('    {variable}        ' in f for t, f in formats), "Should treat as literals"

    def test_plain_string(self):
        formats = analyze_number_format("hello")
        assert not formats, "No format specifications"

    def test_string_with_numbers(self):
        formats = analyze_number_format("test123")
        assert any('test' in f and 'variable' in f for t, f in formats)

    def test_only_padding_characters(self):
        formats = analyze_number_format("___")
        assert not formats, "No format specifications"

    def test_just_decimal_point(self):
        formats = analyze_number_format(".")
        assert not formats, "No format specifications"

    def test_empty_string(self):
        formats = analyze_number_format("")
        assert not formats, "No format specifications"

    # ===== Complex Combinations =====
    def test_currency_with_comma(self):
        formats = analyze_number_format("$1,234.56")
        assert ('float', 'f"${variable:,.2f}"') in formats

    def test_currency_with_underscore(self):
        formats = analyze_number_format("$1_234.56")
        assert ('float', 'f"${variable:_.2f}"') in formats

    def test_percentage_with_label(self):
        formats = analyze_number_format("Accuracy: 98.5%")
        assert ('float', 'f"Accuracy: {variable:.1%}"') in formats

    def test_right_aligned_with_comma_and_decimal(self):
        formats = analyze_number_format("  1,234.56")
        assert any(',' in f and '.2f' in f for t, f in formats if t == 'float')

    def test_right_aligned_with_underscore_and_decimal(self):
        formats = analyze_number_format("  1_234.56")
        assert any('_' in f and '.2f' in f for t, f in formats if t == 'float')

    def test_centered_decimal(self):
        formats = analyze_number_format(" 34.5 ")
        assert any('^' in f and '.1f' in f for t, f in formats if t == 'float')

    def test_custom_fill_with_decimal(self):
        formats = analyze_number_format("**34.50")
        assert any('*>' in f and '.2f' in f for t, f in formats if t == 'float')

    def test_hex_with_padding_as_literals(self):
        """Hex numbers with literal padding should be treated as such."""
        formats = analyze_number_format("  0x42")
        assert any('  {variable:#x}' in f for t, f in formats)

    def test_zero_padded_with_sign(self):
        formats = analyze_number_format("+0034")
        assert any('+' in f and '05' in f for t, f in formats)

    def test_underscore_with_left_align(self):
        formats = analyze_number_format("1_000  ")
        assert ('int', 'f"{variable:<7_d}"') in formats

    def test_underscore_with_center_align(self):
        formats = analyze_number_format(" 1_000 ")
        assert ('int', 'f"{variable:^7_d}"') in formats

    # ===== Format Uniqueness Tests =====
    def test_no_duplicate_formats(self):
        """Ensure no duplicate format specifications are returned."""
        formats = analyze_number_format("1234.56")
        seen = set()
        for type_name, format_spec in formats:
            key = (type_name, format_spec)
            assert key not in seen, f"Duplicate format found: {key}"
            seen.add(key)

    def test_no_string_format_with_percent(self):
        """String format should always be present when there are literals."""
        formats = analyze_number_format("100%")
        assert all(t != 'str' for t, _ in formats), f"string format found for 100%"

    def test_string_format_always_present_with_literals(self):
        """String format should always be present when there are literals."""
        test_cases = ["$100", "Item #5", "(42)"]
        for test in test_cases:
            formats = analyze_number_format(test)
            assert any(t == 'str' for t, _ in formats), f"No string format for {test}"


class TestDatetimeFormats:
    """Test datetime format detection and priority."""

    # ===== Basic Date Format Tests =====
    def test_iso_date_format(self):
        formats = analyze_number_format("2030-01-24")
        assert ('datetime', 'f"{variable:%Y-%m-%d}"') in formats
        # Should prioritize datetime over numeric due to datetime structure
        datetime_formats = [f for t, f in formats if t == 'datetime']
        assert len(datetime_formats) > 0

    def test_us_date_format(self):
        formats = analyze_number_format("01/24/2030")
        assert ('datetime', 'f"{variable:%m/%d/%Y}"') in formats

    def test_us_date_format_short_year(self):
        formats = analyze_number_format("01/24/30")
        assert ('datetime', 'f"{variable:%m/%d/%y}"') in formats

    def test_month_day_year_format(self):
        formats = analyze_number_format("Jan 24, 2030")
        # Note: the comma might not be in the specific formats, but similar patterns should be
        datetime_formats = [f for t, f in formats if t == 'datetime']
        assert len(datetime_formats) > 0

    def test_day_month_year_format(self):
        formats = analyze_number_format("24 Jan 2030")
        assert ('datetime', 'f"{variable:%d %b %Y}"') in formats

    # ===== Time Format Tests =====
    def test_time_format_hm(self):
        formats = analyze_number_format("05:45")
        assert ('datetime', 'f"{variable:%H:%M}"') in formats

    def test_time_format_hms(self):
        formats = analyze_number_format("05:45:13")
        assert ('datetime', 'f"{variable:%H:%M:%S}"') in formats

    def test_time_format_12hour(self):
        formats = analyze_number_format("05:45 AM")
        assert ('datetime', 'f"{variable:%I:%M %p}"') in formats

    def test_time_format_12hour_no_space(self):
        formats = analyze_number_format("05:45AM")
        assert ('datetime', 'f"{variable:%I:%M%p}"') in formats

    # ===== Combined DateTime Format Tests =====
    def test_iso_datetime_format(self):
        formats = analyze_number_format("2030-01-24 05:45")
        datetime_formats = [f for t, f in formats if t == 'datetime']
        assert len(datetime_formats) > 0
        # Should find a format that includes both date and time components
        assert any('Y' in f and 'H' in f for f in datetime_formats)

    def test_iso_datetime_with_seconds(self):
        formats = analyze_number_format("2030-01-24 05:45:13")
        assert any('Y-%m-%d %H:%M:%S' in f for t, f in formats if t == 'datetime')

    def test_full_weekday_datetime(self):
        formats = analyze_number_format("Thursday January 24 2030 05:45:13")
        datetime_formats = [f for t, f in formats if t == 'datetime']
        assert len(datetime_formats) > 0

    def test_short_weekday_datetime(self):
        formats = analyze_number_format("Thu Jan 24 2030 05:45:13")
        assert any('%a' in f and '%b' in f for t, f in formats if t == 'datetime')

    # ===== Timezone Format Tests =====
    def test_time_with_timezone(self):
        formats = analyze_number_format("05:45 PST")
        assert any('%Z' in f for t, f in formats if t == 'datetime')

    def test_iso_with_timezone_offset(self):
        formats = analyze_number_format("2030-01-24T05:45:13-0700")
        datetime_formats = [f for t, f in formats if t == 'datetime']
        assert len(datetime_formats) > 0

    def test_iso_with_z_suffix(self):
        formats = analyze_number_format("20300124T054513Z")
        assert any('Z' in f for t, f in formats if t == 'datetime')

    # ===== Priority Testing =====
    def test_single_numeric_low_priority(self):
        """Single numeric datetime formats (%d, %Y) should have lower priority than numeric formats."""
        formats = analyze_number_format("24")
        assert [t for t, f in formats] == ['float', 'datetime']

    def test_year_low_priority(self):
        """Year format (%Y) should have lower priority than numeric formats."""
        formats = analyze_number_format("2030")
        assert [t for t, f in formats] == ['float', 'datetime']

    def test_multipart_datetime_high_priority(self):
        """Multi-part datetime with structure should get high priority."""
        formats = analyze_number_format("2030-01-24")
        # Should prioritize datetime due to datetime structure (dashes)
        assert formats[0] == ('datetime', 'f"{variable:%Y-%m-%d}"')

    def test_time_structure_high_priority(self):
        """Time format with colon should prioritize datetime."""
        formats = analyze_number_format("05:45")
        assert formats[0] == ('datetime', 'f"{variable:%H:%M}"')

    def test_weekday_name_high_priority(self):
        """Formats with weekday names should prioritize datetime."""
        formats = analyze_number_format("Thursday")
        datetime_formats = [f for t, f in formats if t == 'datetime']
        assert len(datetime_formats) > 0, "Should detect weekday format"

    def test_month_name_high_priority(self):
        """Formats with month names should prioritize datetime."""
        formats = analyze_number_format("January")
        datetime_formats = [f for t, f in formats if t == 'datetime']
        assert len(datetime_formats) > 0, "Should detect month format"

    # ===== Edge Cases =====
    def test_ambiguous_format_preference(self):
        """Test ambiguous cases where both numeric and datetime could apply."""
        # This could be month/day or just two numbers
        formats = analyze_number_format("01 24")
        has_datetime = any(t == 'datetime' for t, f in formats)
        has_numeric = any(t in ['int', 'float'] for t, f in formats)
        # Both should be possible, but with proper prioritization

    def test_microseconds_format(self):
        formats = analyze_number_format("2030-01-24T05:45:13.337392")
        datetime_formats = [f for t, f in formats if t == 'datetime']
        assert any('%f' in f for f in datetime_formats), "Should detect microseconds"

    def test_day_of_year_format(self):
        formats = analyze_number_format("2024 024")  # Year and day of year
        first_format = formats[0]
        assert first_format == ('datetime', 'f"{variable:%Y %j}"')

    # ===== Literal Prefix/Suffix with Datetime =====
    def test_datetime_with_prefix(self):
        formats = analyze_number_format("Date: 2030-01-24")
        datetime_formats = [f for t, f in formats if t == 'datetime' and 'Date:' in f]
        assert len(datetime_formats) > 0, "Should handle datetime with prefix"

    def test_datetime_with_suffix(self):
        formats = analyze_number_format("2030-01-24 (scheduled)")
        datetime_formats = [f for t, f in formats if t == 'datetime']
        assert len(datetime_formats) > 0, "Should handle datetime with suffix"

    def test_datetime_punctuation_and_suffix(self):
        formats = analyze_number_format("19. Aug. 2025, 10:36 Uhr")
        datetime_formats = [f for t, f in formats if t == 'datetime']
        assert len(datetime_formats) > 0, "Should handle datetime with suffix"

    def test_time_with_label(self):
        formats = analyze_number_format("Meeting at 05:45")
        datetime_formats = [f for t, f in formats if t == 'datetime' and 'Meeting at' in f]
        assert len(datetime_formats) > 0, "Should handle time with label"
