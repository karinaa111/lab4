from django import forms

class TerminalForm(forms.Form):
    data_text = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'placeholder': '$ cd /\n$ ls\ndir a\n14848514 b.txt\n...',
            'rows': 8,
        }),
        label='Термінальний вивід (текст)'
    )
    data_file = forms.FileField(
        required=False,
        label='Або завантажте .txt файл'
    )

    def clean(self):
        cleaned = super().clean()
        if not cleaned.get('data_text') and not cleaned.get('data_file'):
            raise forms.ValidationError('Введіть дані або завантажте файл.')
        return cleaned
