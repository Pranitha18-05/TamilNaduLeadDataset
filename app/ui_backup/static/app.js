// ==========================================================
// ELEMENTS
// ==========================================================

const citySelectButton =
    document.getElementById(
        "citySelectButton"
    );

const citySelectText =
    document.getElementById(
        "citySelectText"
    );

const cityOptions =
    document.getElementById(
        "cityOptions"
    );


const shopTypeSelectButton =
    document.getElementById(
        "shopTypeSelectButton"
    );

const shopTypeSelectText =
    document.getElementById(
        "shopTypeSelectText"
    );

const shopTypeOptions =
    document.getElementById(
        "shopTypeOptions"
    );


const applyButton =
    document.getElementById(
        "applyButton"
    );

const clearButton =
    document.getElementById(
        "clearButton"
    );

const downloadButton =
    document.getElementById(
        "downloadButton"
    );


const resultCount =
    document.getElementById(
        "resultCount"
    );

const selectedCityCount =
    document.getElementById(
        "selectedCityCount"
    );

const selectedShopTypeCount =
    document.getElementById(
        "selectedShopTypeCount"
    );

const resultMessage =
    document.getElementById(
        "resultMessage"
    );

const tableContainer =
    document.getElementById(
        "tableContainer"
    );


// ==========================================================
// SELECTED VALUES
// ==========================================================

let selectedCities = [];

let selectedShopTypes = [];


// ==========================================================
// LOAD FILTER OPTIONS
// ==========================================================

async function loadFilters() {

    try {

        const response =
            await fetch(
                "/api/filters"
            );


        const data =
            await response.json();


        createCityOptions(
            data.cities
        );


        createShopTypeOptions(
            data.shop_types
        );


    } catch (error) {

        console.error(
            "Failed to load filters:",
            error
        );


        resultMessage.textContent =
            "Unable to load filter options.";

    }
}


// ==========================================================
// CREATE CITY OPTIONS
// ==========================================================

function createCityOptions(
    cities
) {

    cityOptions.innerHTML = "";


    cities.forEach(
        city => {

            const label =
                document.createElement(
                    "label"
                );


            label.className =
                "multi-option";


            const checkbox =
                document.createElement(
                    "input"
                );


            checkbox.type =
                "checkbox";


            checkbox.value =
                city;


            checkbox.addEventListener(
                "change",
                () => {

                    updateSelectedCities();

                }
            );


            const text =
                document.createElement(
                    "span"
                );


            text.textContent =
                city;


            label.appendChild(
                checkbox
            );


            label.appendChild(
                text
            );


            cityOptions.appendChild(
                label
            );

        }
    );

}


// ==========================================================
// CREATE SHOP TYPE OPTIONS
// ==========================================================

function createShopTypeOptions(
    shopTypes
) {

    shopTypeOptions.innerHTML = "";


    shopTypes.forEach(
        shopType => {

            const label =
                document.createElement(
                    "label"
                );


            label.className =
                "multi-option";


            const checkbox =
                document.createElement(
                    "input"
                );


            checkbox.type =
                "checkbox";


            checkbox.value =
                shopType;


            checkbox.addEventListener(
                "change",
                () => {

                    updateSelectedShopTypes();

                }
            );


            const text =
                document.createElement(
                    "span"
                );


            text.textContent =
                shopType;


            label.appendChild(
                checkbox
            );


            label.appendChild(
                text
            );


            shopTypeOptions.appendChild(
                label
            );

        }
    );

}


// ==========================================================
// UPDATE SELECTED CITIES
// ==========================================================

function updateSelectedCities() {

    selectedCities =
        Array.from(
            cityOptions.querySelectorAll(
                'input[type="checkbox"]:checked'
            )
        ).map(
            checkbox =>
                checkbox.value
        );


    updateCityDisplay();

    updateSelectionCounts();
}


// ==========================================================
// UPDATE SELECTED SHOP TYPES
// ==========================================================

function updateSelectedShopTypes() {

    selectedShopTypes =
        Array.from(
            shopTypeOptions.querySelectorAll(
                'input[type="checkbox"]:checked'
            )
        ).map(
            checkbox =>
                checkbox.value
        );


    updateShopTypeDisplay();

    updateSelectionCounts();
}


// ==========================================================
// CITY DISPLAY
// ==========================================================

function updateCityDisplay() {

    if (
        selectedCities.length === 0
    ) {

        citySelectText.textContent =
            "Select cities";

        return;

    }


    if (
        selectedCities.length === 1
    ) {

        citySelectText.textContent =
            selectedCities[0];

        return;

    }


    citySelectText.textContent =
        `${selectedCities.length} cities selected`;
}


// ==========================================================
// SHOP TYPE DISPLAY
// ==========================================================

function updateShopTypeDisplay() {

    if (
        selectedShopTypes.length === 0
    ) {

        shopTypeSelectText.textContent =
            "Select shop types";

        return;

    }


    if (
        selectedShopTypes.length === 1
    ) {

        shopTypeSelectText.textContent =
            selectedShopTypes[0];

        return;

    }


    shopTypeSelectText.textContent =
        `${selectedShopTypes.length} shop types selected`;
}


// ==========================================================
// COUNTS
// ==========================================================

function updateSelectionCounts() {

    selectedCityCount.textContent =
        selectedCities.length;


    selectedShopTypeCount.textContent =
        selectedShopTypes.length;
}


// ==========================================================
// OPEN / CLOSE CITY DROPDOWN
// ==========================================================

citySelectButton.addEventListener(
    "click",
    event => {

        event.stopPropagation();

        cityOptions.classList.toggle(
            "show"
        );

        shopTypeOptions.classList.remove(
            "show"
        );

    }
);


// ==========================================================
// OPEN / CLOSE SHOP TYPE DROPDOWN
// ==========================================================

shopTypeSelectButton.addEventListener(
    "click",
    event => {

        event.stopPropagation();

        shopTypeOptions.classList.toggle(
            "show"
        );

        cityOptions.classList.remove(
            "show"
        );

    }
);


// ==========================================================
// CLOSE DROPDOWNS
// ==========================================================

document.addEventListener(
    "click",
    () => {

        cityOptions.classList.remove(
            "show"
        );

        shopTypeOptions.classList.remove(
            "show"
        );

    }
);


// ==========================================================
// PREVENT DROPDOWN CLOSING WHEN CLICKING OPTIONS
// ==========================================================

cityOptions.addEventListener(
    "click",
    event => {

        event.stopPropagation();

    }
);


shopTypeOptions.addEventListener(
    "click",
    event => {

        event.stopPropagation();

    }
);


// ==========================================================
// APPLY FILTERS
// ==========================================================

async function applyFilters() {

    if (
        selectedCities.length === 0
        ||
        selectedShopTypes.length === 0
    ) {

        resultCount.textContent =
            "0";


        resultMessage.textContent =
            "Select at least one city and one shop type.";


        downloadButton.disabled =
            true;


        tableContainer.innerHTML = `

            <div class="empty-state">

                <div class="empty-icon">
                    !
                </div>

                <h3>
                    Select both filters
                </h3>

                <p>
                    Choose one or more cities and
                    shop types.
                </p>

            </div>

        `;

        return;

    }


    const params =
        new URLSearchParams();


    // ------------------------------------------------------
    // MULTIPLE CITIES
    // ------------------------------------------------------

    selectedCities.forEach(
        city => {

            params.append(
                "cities",
                city
            );

        }
    );


    // ------------------------------------------------------
    // MULTIPLE SHOP TYPES
    // ------------------------------------------------------

    selectedShopTypes.forEach(
        shopType => {

            params.append(
                "shop_types",
                shopType
            );

        }
    );


    resultMessage.textContent =
        "Loading matching businesses...";


    tableContainer.innerHTML = `

        <div class="empty-state">

            <h3>
                Loading...
            </h3>

        </div>

    `;


    try {

        const response =
            await fetch(
                `/api/businesses?${params.toString()}`
            );


        const data =
            await response.json();


        resultCount.textContent =
            data.total;


        downloadButton.disabled =
            data.total === 0;


        resultMessage.textContent =
            `${data.total} matching businesses found.`;


        renderResults(
            data.records
        );


    } catch (error) {

        console.error(
            "Filter error:",
            error
        );


        resultMessage.textContent =
            "Unable to load business records.";


        downloadButton.disabled =
            true;

    }

}


// ==========================================================
// DOWNLOAD FILTERED EXCEL
// ==========================================================

downloadButton.addEventListener(
    "click",
    () => {

        if (
            selectedCities.length === 0
            ||
            selectedShopTypes.length === 0
        ) {

            return;

        }


        const params =
            new URLSearchParams();


        selectedCities.forEach(
            city => {

                params.append(
                    "cities",
                    city
                );

            }
        );


        selectedShopTypes.forEach(
            shopType => {

                params.append(
                    "shop_types",
                    shopType
                );

            }
        );


        window.location.href =
            `/api/download?${params.toString()}`;

    }
);


// ==========================================================
// CLEAR FILTERS
// ==========================================================

clearButton.addEventListener(
    "click",
    () => {

        selectedCities = [];

        selectedShopTypes = [];


        cityOptions
            .querySelectorAll(
                'input[type="checkbox"]'
            )
            .forEach(
                checkbox => {

                    checkbox.checked =
                        false;

                }
            );


        shopTypeOptions
            .querySelectorAll(
                'input[type="checkbox"]'
            )
            .forEach(
                checkbox => {

                    checkbox.checked =
                        false;

                }
            );


        updateCityDisplay();

        updateShopTypeDisplay();

        updateSelectionCounts();


        resultCount.textContent =
            "0";


        resultMessage.textContent =
            "Select cities and shop types to begin.";


        downloadButton.disabled =
            true;


        tableContainer.innerHTML = `

            <div class="empty-state">

                <div class="empty-icon">
                    +
                </div>

                <h3>
                    No filters selected
                </h3>

                <p>
                    Choose one or more cities and
                    shop types.
                </p>

            </div>

        `;

    }
);


// ==========================================================
// RENDER RESULTS
// ==========================================================

function renderResults(
    records
) {

    if (
        !records
        ||
        records.length === 0
    ) {

        tableContainer.innerHTML = `

            <div class="empty-state">

                <h3>
                    No matching businesses
                </h3>

                <p>
                    No records match the selected
                    cities and shop types.
                </p>

            </div>

        `;

        return;

    }


    const columns = [

        "city",
        "tier",
        "main_category",
        "shop_type",
        "shop_name",
        "address",
        "phone",
        "website",
        "latitude",
        "longitude",
        "osm_type",
        "has_website",
        "lead_percentage",
        "lead_score",
        "lead_priority",
        "verified_website",
        "facebook_link",
        "instagram_link",
        "email"

    ];


    let html =
        "<table>";


    html +=
        "<thead><tr>";


    columns.forEach(
        column => {

            html += `
                <th>
                    ${formatColumnName(column)}
                </th>
            `;

        }
    );


    html +=
        "</tr></thead>";


    html +=
        "<tbody>";


    records.forEach(
        record => {

            html +=
                "<tr>";


            columns.forEach(
                column => {

                    let value =
                        record[column] || "";


                    if (
                        (
                            column === "website"
                            ||
                            column === "verified_website"
                            ||
                            column === "instagram_link"
                            ||
                            column === "facebook_link"
                        )
                        &&
                        value.startsWith(
                            "http"
                        )
                    ) {

                        value = `
                            <a
                                href="${escapeHtml(value)}"
                                target="_blank"
                                rel="noopener noreferrer"
                            >
                                Open
                            </a>
                        `;

                    }


                    if (
                        column ===
                        "lead_priority"
                    ) {

                        value = `
                            <span
                                class="priority ${escapeHtml(value)}"
                            >
                                ${escapeHtml(value)}
                            </span>
                        `;

                    }


                    html += `
                        <td>
                            ${value}
                        </td>
                    `;

                }
            );


            html +=
                "</tr>";

        }
    );


    html +=
        "</tbody>";


    html +=
        "</table>";


    tableContainer.innerHTML =
        html;

}


// ==========================================================
// FORMAT COLUMN NAME
// ==========================================================

function formatColumnName(
    column
) {

    return column
        .replaceAll(
            "_",
            " "
        )
        .replace(
            /\b\w/g,
            letter =>
                letter.toUpperCase()
        );

}


// ==========================================================
// ESCAPE HTML
// ==========================================================

function escapeHtml(
    value
) {

    return String(value)
        .replaceAll(
            "&",
            "&amp;"
        )
        .replaceAll(
            "<",
            "&lt;"
        )
        .replaceAll(
            ">",
            "&gt;"
        )
        .replaceAll(
            '"',
            "&quot;"
        )
        .replaceAll(
            "'",
            "&#039;"
        );

}

// ==========================================================
// CLOSE DROPDOWNS ON OUTSIDE CLICK
// ==========================================================
document.addEventListener("click", () => {
    cityOptions.classList.remove("show");
    shopTypeOptions.classList.remove("show");
});

// ==========================================================
// RENDER DATA TABLE
// ==========================================================
function renderTable(records) {
    if (records.length === 0) {
        tableContainer.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon">⚠</div>
                <h3>No results found</h3>
                <p>Try matching different combinations of cities and shop types.</p>
            </div>
        `;
        downloadButton.disabled = true;
        return;
    }

    // Build the table shell
    let html = `
        <table>
            <thead>
                <tr>
                    <th>City</th>
                    <th>Priority</th>
                    <th>Score</th>
                    <th>Shop Type</th>
                    <th>Shop Name</th>
                    <th>Phone</th>
                    <th>Website</th>
                    <th>Email</th>
                </tr>
            </thead>
            <tbody>
    `;

    // Populate table rows dynamically
    records.forEach(row => {
        // Clean display data
        const phone = row.phone !== "nan" ? row.phone : "-";
        const email = row.email !== "nan" ? row.email : "-";
        const website = row.verified_website || row.website || "-";
        
        // Priority color class
        const pClass = (row.lead_priority || "LOW").toUpperCase();

        html += `
            <tr>
                <td><strong>${row.city}</strong></td>
                <td><span class="priority ${pClass}">${row.lead_priority || 'LOW'}</span></td>
                <td>${row.lead_score || '0'}</td>
                <td>${row.shop_type}</td>
                <td>${row.shop_name}</td>
                <td>${phone}</td>
                <td>${website !== "-" ? `<a href="${website}" target="_blank">Link</a>` : "-"}</td>
                <td>${email}</td>
            </tr>
        `;
    });

    html += `</tbody></table>`;
    tableContainer.innerHTML = html;
    downloadButton.disabled = false;
}

// ==========================================================
// FETCH FILTERED BUSINESSES (APPLY FILTERS)
// ==========================================================
applyButton.addEventListener("click", async () => {
    if (selectedCities.length === 0 || selectedShopTypes.length === 0) {
        alert("Please select at least one city and one shop type.");
        return;
    }

    resultMessage.textContent = "Loading matching entries...";
    applyButton.disabled = true;
    applyButton.textContent = "Filtering...";

    try {
        // Construct query parameters cleanly URL encoded
        const params = new URLSearchParams();
        selectedCities.forEach(c => params.append("cities", c));
        selectedShopTypes.forEach(s => params.append("shop_types", s));

        const response = await fetch(`/api/businesses?${params.toString()}`);
        const data = await response.json();

        // Update indicators
        resultCount.textContent = data.total;
        resultMessage.textContent = `Found ${data.total} businesses matching your criteria.`;

        // Render matching table UI
        renderTable(data.records);

    } catch (error) {
        console.error("Filter request failed:", error);
        resultMessage.textContent = "Error loading filtered records.";
    } finally {
        applyButton.disabled = false;
        applyButton.textContent = "Apply Filters";
    }
});

// ==========================================================
// DOWNLOAD EXCEL FILE
// ==========================================================
downloadButton.addEventListener("click", () => {
    const params = new URLSearchParams();
    selectedCities.forEach(c => params.append("cities", c));
    selectedShopTypes.forEach(s => params.append("shop_types", s));

    // Open streaming API directly to trigger automatic download dialog
    window.location.href = `/api/download?${params.toString()}`;
});

// ==========================================================
// CLEAR FILTER SELECTIONS
// ==========================================================
clearButton.addEventListener("click", () => {
    // Uncheck boxes
    cityOptions.querySelectorAll('input[type="checkbox"]').forEach(cb => cb.checked = false);
    shopTypeOptions.querySelectorAll('input[type="checkbox"]').forEach(cb => cb.checked = false);

    // Reset arrays
    selectedCities = [];
    selectedShopTypes = [];

    // Reset Text elements
    updateCityDisplay();
    updateShopTypeDisplay();
    updateSelectionCounts();

    resultCount.textContent = "0";
    resultMessage.textContent = "Select cities and shop types to begin.";
    downloadButton.disabled = true;

    // Reset default empty state
    tableContainer.innerHTML = `
        <div class="empty-state">
            <div class="empty-icon">+</div>
            <h3>No filters selected</h3>
            <p>Choose one or more cities and shop types from the left panel.</p>
        </div>
    `;
});

// Initialize on page bootup
loadFilters();



// ==========================================================
// START
// ==========================================================

loadFilters();