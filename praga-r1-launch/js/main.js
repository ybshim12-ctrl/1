document.addEventListener('DOMContentLoaded', () => {
    // --- Data Dictionary ---
    const detailData = {
        // Specs
        'engine': {
            title: 'R-A Praga T Engine',
            img: 'assets/img/gallery-new-3.jpg',
            desc: '2.0리터 4기통 엔진, 365마력의 강력한 출력. 알피느 르노의 스페셜 레이싱 디비전이 제작하고 프라가가 독자적으로 튜닝하여 내구성과 퍼포먼스를 극대화했습니다. 4500km 주행 후 오버홀이 필요한 긴 수명을 자랑합니다.'
        },
        'fuel': {
            title: 'Endurance Fuel System',
            img: 'assets/img/gallery-new-6.jpg',
            desc: '92리터 대용량 연료 탱크와 듀얼 펌프 시스템. 연료량이 적을 때도 안정적인 연료 공급을 보장하며, 약 90분간의 레이싱이 가능합니다. 내구 레이스에 최적화된 설계입니다.'
        },
        'gearbox': {
            title: 'Hewland JFR Gearbox',
            img: 'assets/img/gallery-new-5.jpg',
            desc: 'Hewland JFR 6단 시퀀셜 기어박스. 패들 시프트와 오토 블립 기능이 포함되어 있어 빠르고 정확한 변속이 가능합니다. 기어비를 쉽게 변경할 수 있도록 설계되어 다양한 트랙에 대응합니다.'
        },
        'suspension': {
            title: 'Bespoke Suspension',
            img: 'assets/img/gallery-new-2.jpg',
            desc: '더블 위시본 및 인보드 푸시로드 서스펜션. 코니(Koni) 2-way 조절식 댐퍼와 안티롤 바를 정밀하게 조절하여 트랙 상황에 맞는 최적의 그립과 핸들링을 제공합니다.'
        },
        // Safety
        'monocoque': {
            title: 'Carbon Monocoque',
            img: 'assets/img/safety-car.png',
            desc: 'Zylon 패널과 2세대 카본 모노코크 구조로 운전자를 완벽하게 보호합니다. F1 수준의 안전 기준을 충족하며, 가볍지만 강철보다 강한 강성을 자랑합니다.'
        },
        'crash': {
            title: 'Crash Structures',
            img: 'assets/img/gallery-new-1.jpg',
            desc: '전면 및 후면에 배치된 고강도 카본 크래시 박스는 충돌 시 에너지를 효과적으로 흡수하여 생존 공간을 확보합니다. 측면 충돌 구조물 역시 강화되었습니다.'
        },
        'interior': {
            title: 'Interior Safety',
            img: 'assets/img/gallery-new-5.jpg',
            desc: '충격 흡수식 스티어링 컬럼, SCHROTH 6점식 안전벨트, 기계식 소화 시스템 등 드라이버의 안전을 위한 모든 장비가 기본으로 탑재되어 있습니다. 도어 힌지는 비상시 탈착이 가능합니다.'
        },
        'fuel_safety': { // Matches data-safety="fuel" in HTML
            title: 'Fuel Cell Safety',
            img: 'assets/img/gallery-new-6.jpg',
            desc: 'FIA FT3-1999 인증을 받은 폼 충전식 연료 탱크는 충돌 시 화재 위험을 최소화합니다. 엔진룸과 캐빈에 모두 적용되는 소화 시스템과 연동됩니다.'
        }
    };

    // --- Modal Logic ---
    const modal = document.getElementById('info-modal');
    const modalTitle = document.getElementById('modal-title');
    const modalImg = document.getElementById('modal-img');
    const modalDesc = document.getElementById('modal-desc');
    const closeBtn = document.querySelector('.close-modal');

    function openModal(key) {
        const data = detailData[key];
        // Fix for "fuel" vs "fuel_safety" if key is reused or just handle based on context
        // In HTML: data-spec="fuel" and data-safety="fuel"
        // Let's use a mapping if needed, but for now assuming uniqueness or key override
        let finalKey = key;
        if (key === 'fuel' && !detailData[key]) finalKey = 'fuel_safety'; // Just in case

        // Actually, let's just make sure the HTML data attributes map correctly.
        // HTML has data-safety="fuel" which maps to 'fuel_safety' key in my logic?
        // No, HTML has data-safety="fuel". I should update HTML or JS.
        // Let's update JS key to match HTML attribute directly or map it.
        // HTML: data-safety="fuel" -> JS key 'fuel_safety' ? No, 'fuel' key exists.
        // Wait, Spec 'fuel' and Safety 'fuel' are different in my JS object keys?
        // Spec: 'fuel', Safety: 'fuel_safety'.
        // I need to make sure the HTML calls the right key.
        // HTML Spec: data-spec="fuel" -> key 'fuel'
        // HTML Safety: data-safety="fuel" -> key 'fuel_safety' (I should change HTML to data-safety="fuel_safety")

        if (data) {
            modalTitle.textContent = data.title;
            modalImg.src = data.img;
            modalDesc.textContent = data.desc;
            modal.style.display = 'block';
            document.body.style.overflow = 'hidden'; // Disable scroll
        } else if (key === 'fuel' && detailData['fuel_safety']) {
             // Fallback logic if needed, but better to fix data
             const d = detailData['fuel_safety'];
             modalTitle.textContent = d.title;
             modalImg.src = d.img;
             modalDesc.textContent = d.desc;
             modal.style.display = 'block';
             document.body.style.overflow = 'hidden';
        }
    }

    // Spec Rows Click
    document.querySelectorAll('.spec-row.interactive').forEach(row => {
        row.addEventListener('click', () => {
            const key = row.getAttribute('data-spec');
            openModal(key);
        });
    });

    // Safety Grid Click
    document.querySelectorAll('.safety-item').forEach(item => {
        item.addEventListener('click', () => {
            const key = item.getAttribute('data-safety');
            // Mapping for safety items if needed
            if (key === 'fuel') openModal('fuel_safety');
            else openModal(key);
        });
    });

    // Close Modal
    closeBtn.addEventListener('click', () => {
        modal.style.display = 'none';
        document.body.style.overflow = 'auto';
    });

    window.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.style.display = 'none';
            document.body.style.overflow = 'auto';
        }
    });

    // --- Mobile Menu ---
    const menuBtn = document.querySelector('.mobile-menu-btn');
    const navLinks = document.querySelector('.nav-links');

    menuBtn.addEventListener('click', () => {
        navLinks.classList.toggle('active');
    });
});
