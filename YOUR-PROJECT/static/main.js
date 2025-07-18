document.getElementById("postForm").addEventListener("submit", async function (e) {
  e.preventDefault();
});
document.getElementById("role").addEventListener("change", function () {
  const roleOtherLabel = document.getElementById("roleOtherLabel");
  if (this.value === "others") {
    roleOtherLabel.style.display = "block";
  } else {
    roleOtherLabel.style.display = "none";
  }
});
 document.getElementById("role").addEventListener("change", function () {
      const roleOtherLabel = document.getElementById("roleOtherLabel");
      roleOtherLabel.style.display = this.value === "others" ? "block" : "none";
    });

