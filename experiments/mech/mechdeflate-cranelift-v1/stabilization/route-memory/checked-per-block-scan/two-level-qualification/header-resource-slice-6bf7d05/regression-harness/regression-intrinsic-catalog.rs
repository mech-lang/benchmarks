use std::sync::{Arc, OnceLock};

pub fn source_native_plan_catalog() -> Arc<mech_core::FunctionCatalog> {
    source_catalog()
}

pub fn source_catalog() -> Arc<mech_core::FunctionCatalog> {
    static CATALOG: OnceLock<Arc<mech_core::FunctionCatalog>> = OnceLock::new();
    CATALOG.get_or_init(|| {
        let mut catalog = mech_core::FunctionCatalogBuilder::new();
        mech_engine::install_intrinsic_native_plan(&mut catalog).unwrap();
        mech_engine::install_intrinsic_resident(&mut catalog).unwrap();
        mech_engine::install_intrinsic_source(&mut catalog).unwrap();
        Arc::new(catalog.build().unwrap())
    }).clone()
}
