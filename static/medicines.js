let editingId = null;

document.querySelectorAll(".edit-medicine").forEach(button => {
    button.addEventListener("click", () => {
        editingId = button.dataset.id;
        document.getElementById("medicineName").value = button.dataset.name;
        document.getElementById("price").value = button.dataset.price;
        document.getElementById("stock").value = button.dataset.stock;
        document.getElementById("expiryDate").value = button.dataset.expiryDate || "";
        document.querySelector("#medicineForm button").textContent = "Save Changes";
    });
});
document.getElementById("medicineForm").addEventListener("submit", async function(event) {
    event.preventDefault();

   const response = await fetch(editingId === null ? "/medicines" : `/medicines/${editingId}`, {
    method: editingId === null ? "POST" : "PUT",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            name: document.getElementById("medicineName").value,
            price: Number(document.getElementById("price").value),
            stock: Number(document.getElementById("stock").value),
expiry_date: document.getElementById("expiryDate").value || null
        })
    });

    if (response.ok) {
        window.location.reload();
    } else {
        alert("Medicine could not be added");
    }
});
document.querySelectorAll(".delete-medicine").forEach(button => {
    button.addEventListener("click", async () => {
        if (!confirm("Delete this medicine?")) return;

        const response = await fetch(`/medicines/${button.dataset.id}`, {
            method: "DELETE"
        });

        if (response.ok) {
            window.location.reload();
        } else {
            const result = await response.json();
            alert(result.error || "Medicine could not be deleted");
        }
    });
});