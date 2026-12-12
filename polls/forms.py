from django import forms


class PollForm(forms.Form):
    question = forms.CharField(label="Sorun", min_length=5, max_length=180)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for position in range(1, 6):
            self.fields[f"option_{position}"] = forms.CharField(
                label=f"{position}. seçenek", required=False, max_length=80
            )

    def clean(self):
        cleaned = super().clean()
        fields = [f"option_{position}" for position in range(1, 6)]
        seen = set()
        options = []
        for field in fields:
            value = cleaned.get(field)
            if value:
                normalized = value.casefold()
                if normalized in seen:
                    self.add_error(field, "Bu seçenek zaten var.")
                seen.add(normalized)
                options.append(value)
        if not any(field in self.errors for field in fields):
            if not 2 <= len(options) <= 5 or any(
                key.startswith("option_") and key not in fields for key in self.data
            ) or any(len(self.data.getlist(field)) > 1 for field in fields):
                self.add_error(None, "2 ile 5 arasında seçenek ekle.")
        cleaned["options"] = options
        return cleaned


class VoteForm(forms.Form):
    option = forms.ModelChoiceField(
        label="Seçenekler", queryset=None, widget=forms.RadioSelect, empty_label=None,
        error_messages={"required": "Bir seçenek işaretle.", "invalid_choice": "Geçerli bir seçenek işaretle."},
    )

    def __init__(self, poll, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["option"].queryset = poll.options.all()
        self.fields["option"].label_from_instance = lambda option: option.text
