// scraper used to get basic data from visor
// visor capped out at 36k entries though...
// offset is a multiple of 50, limit seems fixed

async function scrape() {
    let offset = 0;
    let limit = 50;
    let total = 77661;
    let allRows = [];
    const baseUrl = "https://visor.vin/api/data/freeway/api/v1/listings";

    while (offset < total) {
        console.log(`current listing offset: ${offset} / ${total}...`);
        
        const params = new URLSearchParams({
            geo_origin_kind: "postal_code",
            geo_origin_value: "98028",
            geo_mode: "radius",
            geo_origin_country: "US",
            geo_distance_value: "200",
            geo_distance_unit: "mi",
            geo_origin_zipcode: "98028",
            geo_type: "radius",
            geo_value: "200",
            geo_unit: "mi",
            maxPrice: "60000",
            maxMileage: "75000",
            agnostic: "true",
            user_latitude: "47.7542",
            user_longitude: "-122.2475",
            limit: limit.toString(),
            offset: offset.toString(),
            columns: "id,vin,year,year_label,make,model,trim,price,price_with_fees,miles,dos_active,inventory_type,exterior_color,state,city,latitude,longitude,dealer_name,dealer_id,photo_urls,stock_number,vdp_url,upfitters,condition,title_status",
            bounds: "47.04346,-127.06934,48.61437,-117.42566"
        });

        try {
            let response = await fetch(`${baseUrl}?${params.toString()}`);
            if (!response.ok) throw new Error(`HTTP ${response.status}`);
            
            let raw = await response.text();
            let data = JSON.parse(raw);
            
            let items = data.rows || [];
            if (items.length === 0) {
                console.log("empty, aborting...");
                break;
            }
            
            allRows.push(...items);
            offset += limit;
            
            await new Promise(r => setTimeout(r, 600));
            
        } catch (err) {
            console.error(`stopped at offset ${offset}: `, err);
            break;
        }
    }

    if (allRows.length > 0) {
        const blob = new Blob([JSON.stringify(allRows, null, 2)], {type: 'application/json'});
        const a = document.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = 'visorlistings.json';
        a.click();
        console.log(`Successfully scraped ${allRows.length} cars.`);
    }
}

scrape();

