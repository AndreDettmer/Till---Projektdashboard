for (const team of document.querySelectorAll("[data-team]")) {
  const people = team.form.querySelector("[data-employee]");
  const update = () => {
    for (const option of people.options) {
      option.hidden = Boolean(team.value && option.dataset.teamId && team.value !== option.dataset.teamId);
      option.disabled = option.hidden;
    }
    if (people.selectedOptions[0]?.disabled) people.value = "";
  };
  team.addEventListener("change", update);
  update();
}
