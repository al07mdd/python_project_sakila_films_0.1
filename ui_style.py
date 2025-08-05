from prompt_toolkit.styles import Style

win98_style = Style.from_dict({
    'dialog':              'bg:#003366 #ffff00',
    'dialog frame.label': 'bg:#0000cc #ffffff bold',
    'dialog.body':         'bg:#003366 #ffff00',
    'dialog shadow':       'bg:#222222',
    'button':              'bg:#003366 #ffff00',
    'button.focused':      'bg:#ffff00 #003366',
    'input':               'bg:#ffffcc #000000',
    'input.cursor':        'bg:#0000cc #ffff00',
})