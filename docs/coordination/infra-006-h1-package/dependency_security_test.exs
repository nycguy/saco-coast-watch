defmodule SymphonyElixir.DependencySecurityTest do
  use ExUnit.Case, async: true

  import Phoenix.LiveViewTest

  test "YamlElixir bounds nested anchor expansion" do
    yaml = """
    foo: &foo
      bar: [a, a, a, a, a, a, a, a, a]
    baz:
      <<: *foo
    """

    assert {:error, %YamlElixir.ParsingError{type: :max_nodes_exceeded}} =
             YamlElixir.read_from_string(yaml, merge_anchors: true, max_nodes: 10)
  end

  test "Phoenix dynamic_tag rejects attacker-controlled tag syntax" do
    assert_raise ArgumentError, ~r/expected dynamic_tag name to be safe HTML/, fn ->
      render_component(&Phoenix.Component.dynamic_tag/1, tag_name: "div onerror=alert(1)")
    end
  end

  test "Decimal rejects oversized exponents and rounding places" do
    assert :error = Decimal.parse("1e1000000")

    assert_raise Decimal.Error, ~r/places outside the exponent range/, fn ->
      Decimal.round(Decimal.new("1.5"), -10_000_000)
    end
  end

  test "resolved dependency versions include security-fixed releases" do
    assert Application.spec(:decimal, :vsn) == ~c"3.2.1"
    assert Application.spec(:ecto, :vsn) == ~c"3.15.0"
    assert Application.spec(:lazy_html, :vsn) == ~c"0.1.17"
    assert Application.spec(:phoenix_live_view, :vsn) == ~c"1.1.36"
    assert Application.spec(:yaml_elixir, :vsn) == ~c"2.13.1"
  end
end
