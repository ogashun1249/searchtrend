require "liquid"
ROWS = Array.new(200) { |i| { "id" => i, "name" => "item#{i}", "price" => i * 10 } }
TEMPLATE = Liquid::Template.parse(<<~HTML)
  <table>{% for r in rows %}<tr class="{% cycle 'odd', 'even' %}"><td>{{ r.id }}</td>
  <td>{{ r.name | upcase | escape }}</td><td>{% if r.price > 1000 %}<b>{{ r.price }}</b>{% else %}{{ r.price }}{% endif %}</td></tr>{% endfor %}</table>
HTML
COUNT = 2_000
WORK = -> { TEMPLATE.render("rows" => ROWS) }
