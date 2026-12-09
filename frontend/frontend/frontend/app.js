
const API = "http://localhost:8000";

let products = [];
let cart = [];

const productList = document.getElementById("productList");
const cartItems = document.getElementById("cartItems");
const chatBox = document.getElementById("chatBox");

function formatPrice(price) {
    return Number(price).toLocaleString("fa-IR");
}

async function loadProducts() {
    try {
        const response = await fetch(`${API}/products`);
        products = await response.json();
        renderProducts(products);
    } catch (error) {
        productList.textContent = "ارتباط با سرور برقرار نشد.";
    }
}

function renderProducts(items) {
    productList.innerHTML = "";

    items.forEach(product => {
        const card = document.createElement("div");
        card.className = "product";

        const img = document.createElement("img");
        img.src = product.image;
        img.alt = product.name;

        const title = document.createElement("h3");
        title.textContent = product.name;

        const price = document.createElement("p");
        price.className = "price";
        price.textContent = formatPrice(product.price) + " تومان";

        const stock = document.createElement("p");
        stock.textContent = "موجودی: " + product.stock;

        const button = document.createElement("button");
        button.textContent = "افزودن به سبد خرید";
        button.addEventListener("click", () => addToCart(product.id));

        card.append(img, title, price, stock, button);
        productList.appendChild(card);
    });
}

function addToCart(id) {
    const product = products.find(p => p.id === id);
    if (!product) return;

    const item = cart.find(p => p.id === id);

    if (item) {
        if (item.quantity >= product.stock) {
            alert("موجودی کافی نیست.");
            return;
        }
        item.quantity++;
    } else {
        if (product.stock < 1) {
            alert("این محصول موجود نیست.");
            return;
        }
        cart.push({ ...product, quantity: 1 });
    }

    renderCart();
}

function renderCart() {
    cartItems.innerHTML = "";

    let total = 0;
    let count = 0;

    cart.forEach(item => {
        total += item.price * item.quantity;
        count += item.quantity;

        const row = document.createElement("div");
        row.className = "cart-row";

        const info = document.createElement("span");
        info.textContent = `${item.name} × ${item.quantity}`;

        const price = document.createElement("span");
        price.textContent = formatPrice(item.price * item.quantity);

        const remove = document.createElement("button");
        remove.textContent = "حذف";
        remove.addEventListener("click", () => {
            cart = cart.filter(p => p.id !== item.id);
            renderCart();
        });

        row.append(info, price, remove);
        cartItems.appendChild(row);
    });

    document.getElementById("totalPrice").textContent =
        formatPrice(total);

    document.getElementById("cartCount").textContent =
        formatPrice(count);
}

document.getElementById("searchInput").addEventListener("input", event => {
    const query = event.target.value.trim().toLowerCase();

    renderProducts(
        products.filter(p => p.name.toLowerCase().includes(query))
    );
});

async function sendMessage() {
    const input = document.getElementById("chatInput");
    const message = input.value.trim();

    if (!message) return;

    addMessage(message, "user-message");
    input.value = "";

    try {
        const response = await fetch(`${API}/chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message })
        });

        const data = await response.json();
        addMessage(data.reply, "bot-message");

        if (data.products) {
            renderProducts(data.products);
        }
    } catch (error) {
        addMessage("ارتباط با دستیار برقرار نشد.", "bot-message");
    }
}

function addMessage(message, className) {
    const div = document.createElement("div");
    div.className = className;
    div.textContent = message;
    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
}

document.getElementById("sendButton")
    .addEventListener("click", sendMessage);

document.getElementById("chatInput")
    .addEventListener("keydown", event => {
        if (event.key === "Enter") sendMessage();
    });

document.getElementById("cartButton")
    .addEventListener("click", () => {
        document.getElementById("cart").scrollIntoView({
            behavior: "smooth"
        });
    });

document.getElementById("checkoutButton")
    .addEventListener("click", async () => {
        if (cart.length === 0) {
            alert("سبد خرید خالی است.");
            return;
        }

        try {
            const response = await fetch(`${API}/orders`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    items: cart.map(item => ({
                        product_id: item.id,
                        quantity: item.quantity
                    }))
                })
            });

            const data = await response.json();

            if (!response.ok) {
                alert(data.detail || "ثبت سفارش ناموفق بود.");
                return;
            }

            const payment = await fetch(`${API}/pay/${data.order_id}`, {
                method: "POST"
            });

            const paymentData = await payment.json();

            if (!payment.ok) {
                alert(paymentData.detail || "پرداخت آزمایشی ناموفق بود.");
                return;
            }

            alert(`سفارش آزمایشی شماره ${data.order_id} پرداخت شد!`);
            cart = [];
            renderCart();
            loadProducts();

        } catch (error) {
            alert("ارتباط با سرور برقرار نشد.");
        }
    });

loadProducts();
