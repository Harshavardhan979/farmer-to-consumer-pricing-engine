import { buildDemoAnalysisResult, DEFAULT_FARMER_INPUT } from "@/data/demoScenario"
import type {
  AnalysisResult,
  FarmerInput,
  FreshnessResult,
  PipelineStage,
} from "@/types/decision"

const PIPELINE_STAGES: PipelineStage[] = [
  { id: "crop_info", label: "Crop information", status: "pending" },
  { id: "price", label: "Price prediction", status: "pending" },
  { id: "demand", label: "Market activity prediction", status: "pending" },
  { id: "freshness", label: "Freshness assessment", status: "pending" },
  { id: "spoilage", label: "Spoilage assessment", status: "pending" },
  { id: "optimization", label: "Decision optimization", status: "pending" },
]

const STAGE_MESSAGES: Record<string, string> = {
  crop_info: "Analyzing market conditions...",
  price: "Running price prediction...",
  demand: "Estimating market activity...",
  freshness: "Assessing crop condition...",
  spoilage: "Evaluating spoilage risk...",
  optimization: "Optimizing selling decision...",
}

function delay(ms: number) {
  return new Promise((resolve) => setTimeout(resolve, ms))
}

export function createInitialPipelineStages(): PipelineStage[] {
  return PIPELINE_STAGES.map((stage) => ({ ...stage, status: "pending" }))
}

export async function simulatePipelineProgress(
  onStageUpdate: (stages: PipelineStage[], message: string) => void,
) {
  const stages = createInitialPipelineStages()

  for (let index = 0; index < stages.length; index += 1) {
    stages[index] = { ...stages[index], status: "active" }
    onStageUpdate([...stages], STAGE_MESSAGES[stages[index].id] ?? "Processing...")
    await delay(450)
    stages[index] = { ...stages[index], status: "complete" }
    onStageUpdate([...stages], STAGE_MESSAGES[stages[index].id] ?? "Processing...")
  }
}

export async function getDemoAnalysis(input: FarmerInput): Promise<AnalysisResult> {
  await delay(300)
  return buildDemoAnalysisResult(input)
}

export async function getDemoFreshnessFromImage(_file?: File): Promise<FreshnessResult> {
  await delay(800)
  const result = buildDemoAnalysisResult()
  return {
    ...result.freshness,
    status: "success",
    isDemo: true,
    assessment: "Demo image analysis: crop appears suitable for near-term sale.",
  }
}

export function getDefaultDemoInput(): FarmerInput {
  return { ...DEFAULT_FARMER_INPUT }
}
