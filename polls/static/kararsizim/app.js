const pollForm = document.querySelector("[data-poll-form]");

if (pollForm) {
    const rows = [...pollForm.querySelectorAll("[data-option]")];
    const actions = pollForm.querySelector("[data-option-actions]");
    const add = actions.querySelector("[data-add]");
    const remove = actions.querySelector("[data-remove]");
    const status = pollForm.querySelector("[data-options-status]");
    const minimum = 2;
    const lastUsed = rows.findLastIndex((row) => row.querySelector("input").value || row.querySelector(".errorlist"));
    let visible = Math.max(minimum, lastUsed + 1);

    function renderOptions() {
        rows.forEach((row, index) => {
            row.hidden = index >= visible;
            row.querySelector("input").disabled = row.hidden;
        });
        add.hidden = visible === rows.length;
        remove.hidden = visible === minimum;
    }

    actions.hidden = false;
    renderOptions();

    add.addEventListener("click", () => {
        visible += 1;
        renderOptions();
        rows[visible - 1].querySelector("input").focus();
        status.textContent = `${visible}. seçenek alanı eklendi.`;
    });

    remove.addEventListener("click", () => {
        rows[visible - 1].querySelector("input").value = "";
        status.textContent = `${visible}. seçenek alanı kaldırıldı.`;
        visible -= 1;
        renderOptions();
        (remove.hidden ? add : remove).focus();
    });
}

const share = document.querySelector("[data-share]");

if (share && navigator.clipboard?.writeText) {
    const button = share.querySelector("[data-copy]");
    const address = share.querySelector("[data-share-url]");
    const status = share.querySelector("[data-share-status]");
    button.hidden = false;

    button.addEventListener("click", async () => {
        try {
            await navigator.clipboard.writeText(address.value);
            status.textContent = "Bağlantı kopyalandı.";
        } catch {
            address.focus();
            address.select();
            status.textContent = "Bağlantıyı seçili alandan kopyalayabilirsin.";
        }
    });
}
