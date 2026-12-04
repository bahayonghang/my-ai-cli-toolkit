"""Bind an outline listbox to its desktop preview pane."""


def bind_selection(outline, title, body, reader, thumbnails):
    """reader posts each callback to the UI loop when that part arrives.

    The pane follows the last selected document. The thumbnail plugin owns
    its own display and receives the selection revision with each result.
    """
    revision = 0

    def select(event):
        nonlocal revision
        selected = event.widget.curselection()
        if not selected:
            return
        document = event.widget.get(selected[0])
        revision += 1
        requested = revision

        def show_title(text):
            if requested == revision:
                title.configure(text=text)

        reader.load_title(document, show_title)
        reader.load_body(document, lambda text: body.configure(text=text))
        reader.load_thumbnail(document, lambda image: thumbnails.offer(requested, image))

    outline.bind("<<ListboxSelect>>", select)
