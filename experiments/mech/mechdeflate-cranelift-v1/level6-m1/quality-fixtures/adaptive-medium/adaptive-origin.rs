use mech_engine::{
    ControlBlock, ControlOperationBody, ControlValue, ExecutableNodeBody, MatchDeclaration,
    ProgramArtifact,
};

fn visit_match(declaration: &MatchDeclaration, artifact: &ProgramArtifact, requested: u32) {
    for arm in &declaration.arms {
        if let Some(guard) = &arm.guard {
            visit_block(guard, artifact, requested);
        }
        visit_block(&arm.body, artifact, requested);
    }
}

fn visit_block(block: &ControlBlock, artifact: &ProgramArtifact, requested: u32) {
    if block.id.0 == requested {
        println!("block {:?}, parameters {:?}", block.id, block.parameters);
        for op in &block.operations {
            let operation = match &op.body {
                ControlOperationBody::Operation { operation, .. } => operation.canonical_name(),
                ControlOperationBody::Recur(target) => format!("recur {target}"),
                ControlOperationBody::Match(_) => "match".into(),
                ControlOperationBody::Comprehension(_) => "comprehension".into(),
                ControlOperationBody::Iteration(_) => "iteration".into(),
                other => format!("{other:?}"),
            };
            println!("{} {} {:?}", op.node, operation, op.inputs);
            for input in &op.inputs {
                if let ControlValue::Constant(id) = input {
                    println!("  constant {id:?} {:?}", artifact.constants().get(*id));
                }
            }
        }
    }
    for op in &block.operations {
        match &op.body {
            ControlOperationBody::Match(declaration) => visit_match(declaration, artifact, requested),
            ControlOperationBody::Iteration(declaration) => visit_block(&declaration.body, artifact, requested),
            _ => {}
        }
    }
}

fn main() {
    let mut args = std::env::args().skip(1);
    let input = args.next().unwrap();
    let requested: u32 = args.next().unwrap().parse().unwrap();
    let artifact = mech_engine::decode_program_artifact_bytecode_v1(&std::fs::read(input).unwrap()).unwrap();
    for node in artifact.nodes() {
        match &node.body {
            ExecutableNodeBody::Match(declaration) | ExecutableNodeBody::Activation(declaration) => {
                visit_match(declaration, &artifact, requested);
            }
            ExecutableNodeBody::Iteration(declaration) => visit_block(&declaration.body, &artifact, requested),
            _ => {}
        }
    }
}
