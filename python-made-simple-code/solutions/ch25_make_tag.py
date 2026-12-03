def make_tag(tag, **attributes):
    text = "<" + tag
    for name, value in attributes.items():
        text += f' {name}="{value}"'
    return text + ">"


print(make_tag("img", src="cat.png", width=200))
print(make_tag("br"))
