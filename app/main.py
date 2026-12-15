
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from contextlib import asynccontextmanager
import os

from app import database

VERSION = os.getenv("APP_VERSION", "local")


@asynccontextmanager
async def lifespan(app: FastAPI):
    database.initialize_database()
    yield


app = FastAPI(
    title="FastAPI Inventory Demo",
    version=VERSION,
    lifespan=lifespan
)


class Item(BaseModel):
    name: str
    description: str = ""


# -------------------------
# WEB UI
# -------------------------

@app.get("/", response_class=HTMLResponse)
def home():
    return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title>FastAPI Inventory Dashboard</title>

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            font-family: Arial, sans-serif;
            background: #f1f5f9;
            margin: 0;
            color: #172554;
        }

        header {
            background: #172554;
            color: white;
            padding: 25px;
            text-align: center;
        }

        main {
            max-width: 950px;
            margin: 30px auto;
            background: white;
            padding: 25px;
            border-radius: 12px;
            box-shadow: 0 3px 12px #00000012;
        }

        input {
            padding: 12px;
            margin: 6px 0;
            border: 1px solid #cbd5e1;
            border-radius: 6px;
            width: 100%;
        }

        button {
            padding: 11px 18px;
            background: #2563eb;
            color: white;
            border: 0;
            border-radius: 6px;
            cursor: pointer;
        }

        button:hover {
            background: #1d4ed8;
        }

        .delete {
            background: #dc2626;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 25px;
        }

        td, th {
            padding: 13px;
            border-bottom: 1px solid #ddd;
            text-align: left;
        }

        th {
            background: #e2e8f0;
        }

        .status {
            color: #15803d;
            font-weight: bold;
        }

        .form-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 12px;
        }

        .message {
            margin-top: 12px;
            color: #15803d;
        }

        @media(max-width: 600px) {
            .form-grid {
                grid-template-columns: 1fr;
            }

            main {
                margin: 12px;
                padding: 16px;
                overflow-x: auto;
            }
        }
    </style>
</head>

<body>

<header>
    <h1>FastAPI Inventory Dashboard</h1>
    <p>Jenkins | Docker | Kubernetes | SQLite + PVC</p>
</header>

<main>

    <h2>Application Status</h2>
    <p class="status" id="status">Checking...</p>

    <h2 id="formTitle">Add Inventory Item</h2>

    <input type="hidden" id="itemId">

    <div class="form-grid">
        <input id="name" placeholder="Item name">
        <input id="description" placeholder="Description">
    </div>

    <button onclick="saveItem()" id="saveButton">Add Item</button>

<button onclick="resetForm()" id="cancelButton"
        style="display:none;background:#64748b;">
    Cancel Update
</button>

    <p id="message" class="message"></p>

    <h2>Inventory Items</h2>

    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Description</th>
                <th>Action</th>
            </tr>
        </thead>

        <tbody id="items"></tbody>
    </table>

    <p id="version"></p>

</main>

<script>


async function loadItems() {
    try {
        const response = await fetch('/items');

        if (!response.ok) {
            throw new Error('Unable to load items');
        }

        const data = await response.json();
        const table = document.getElementById('items');

        table.innerHTML = '';

        data.forEach(item => {

            const row = document.createElement('tr');

            [item.id, item.name, item.description].forEach(value => {
                const cell = document.createElement('td');
                cell.textContent = value;
                row.appendChild(cell);
            });

            const actionCell = document.createElement('td');

            // Edit button
            const editButton = document.createElement('button');
            editButton.textContent = 'Edit';
            editButton.style.marginRight = '6px';
            editButton.onclick = () => editItem(item.id);

            // Delete button
            const deleteButton = document.createElement('button');
            deleteButton.textContent = 'Delete';
            deleteButton.className = 'delete';
            deleteButton.onclick = () => deleteItem(item.id);

            actionCell.appendChild(editButton);
            actionCell.appendChild(deleteButton);

            row.appendChild(actionCell);
            table.appendChild(row);
        });

    } catch (error) {
        document.getElementById('message').textContent = error.message;
    }
}


// Load existing item into form for editing
async function editItem(id) {

    try {

        const response = await fetch('/items/' + id);

        if (!response.ok) {
            throw new Error('Unable to fetch item');
        }

        const item = await response.json();

        document.getElementById('itemId').value = item.id;
        document.getElementById('name').value = item.name;
        document.getElementById('description').value =
            item.description || '';

        document.getElementById('formTitle').textContent =
            'Update Inventory Item';

        document.getElementById('saveButton').textContent =
            'Update Item';

        document.getElementById('cancelButton').style.display =
            'inline-block';

        document.getElementById('name').focus();

    } catch (error) {

        alert(error.message);

    }
}


// Add or Update item
async function saveItem() {

    const id = document.getElementById('itemId').value;

    const name = document.getElementById('name').value.trim();

    const description =
        document.getElementById('description').value.trim();

    if (!name) {
        alert('Please enter an item name');
        return;
    }

    const url = id ? '/items/' + id : '/items';

    const method = id ? 'PUT' : 'POST';

    try {

        const response = await fetch(url, {

            method: method,

            headers: {
                'Content-Type': 'application/json'
            },

            body: JSON.stringify({
                name: name,
                description: description
            })

        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || 'Unable to save item');
        }

        document.getElementById('message').textContent =
            id ? 'Item updated successfully' :
                 'Item added successfully';

        resetForm();

        await loadItems();

    } catch (error) {

        alert(error.message);

    }
}


// Reset form after update or cancel
function resetForm() {

    document.getElementById('itemId').value = '';

    document.getElementById('name').value = '';

    document.getElementById('description').value = '';

    document.getElementById('formTitle').textContent =
        'Add Inventory Item';

    document.getElementById('saveButton').textContent =
        'Add Item';

    document.getElementById('cancelButton').style.display =
        'none';
}


async function addItem() {
    const name = document.getElementById('name').value.trim();

    const description =
        document.getElementById('description').value.trim();

    if (!name) {
        alert('Please enter an item name');
        return;
    }

    const response = await fetch('/items', {
        method: 'POST',

        headers: {
            'Content-Type': 'application/json'
        },

        body: JSON.stringify({
            name: name,
            description: description
        })
    });

    if (!response.ok) {
        alert('Unable to add item');
        return;
    }

    document.getElementById('name').value = '';
    document.getElementById('description').value = '';

    document.getElementById('message').textContent =
        'Item added successfully';

    loadItems();
}


async function deleteItem(id) {
    const response = await fetch('/items/' + id, {
        method: 'DELETE'
    });

    if (!response.ok) {
        alert('Unable to delete item');
        return;
    }

    document.getElementById('message').textContent =
        'Item deleted successfully';

    loadItems();
}


async function initialize() {
    try {
        const health = await fetch('/health');

        document.getElementById('status').textContent =
            health.ok ? 'Application Running' : 'Application Down';

        const versionResponse = await fetch('/version');
        const versionData = await versionResponse.json();

        document.getElementById('version').textContent =
            'Application Version: ' + versionData.version;

        await loadItems();

    } catch (error) {
        document.getElementById('status').textContent =
            'Application unavailable';
    }
}

initialize();

</script>

</body>
</html>
"""


# -------------------------
# REST API
# -------------------------

@app.get("/health")
def health():
    return {"status": "UP"}


@app.get("/version")
def version():
    return {"version": VERSION}


@app.post("/items")
def create_item(item: Item):

    item_id = database.create_item(
        item.name,
        item.description
    )

    return {
        "id": item_id,
        "name": item.name,
        "description": item.description
    }


@app.get("/items")
def get_items():
    return database.get_items()


@app.get("/items/{item_id}")
def get_item(item_id: int):

    item = database.get_item(item_id)

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Item not found"
        )

    return item


@app.put("/items/{item_id}")
def update_item(item_id: int, item: Item):

    updated = database.update_item(
        item_id,
        item.name,
        item.description
    )

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="Item not found"
        )

    return {
        "message": "Item updated successfully",
        "id": item_id,
        "name": item.name,
        "description": item.description
    }



@app.delete("/items/{item_id}")
def delete_item(item_id: int):

    deleted = database.delete_item(item_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Item not found"
        )

    return {"message": "Item deleted"}
