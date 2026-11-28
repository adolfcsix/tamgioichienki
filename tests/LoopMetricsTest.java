public class LoopMetricsTest {
 public static void main(String[] args){
    var w=new LoopMetrics.Window();w.add(1_000_000,50_000_000);w.add(51_000_000,50_000_000);w.add(50_000_000,50_000_000);
    if(w.count!=3||w.sum!=102_000_000||w.max!=51_000_000||w.overBudget!=1)throw new AssertionError();
    if(!w.fields("tick").contains("tick_avg_ms=34.000"))throw new AssertionError(w.fields("tick"));w.clear();if(w.count!=0||w.sum!=0||w.max!=0||w.overBudget!=0)throw new AssertionError();
    var n=new int[]{0};var metrics=new LoopMetrics(false);metrics.runTick(()->n[0]++);metrics.runBroadcast(()->n[0]++);if(n[0]!=2)throw new AssertionError();
    var old=System.out;var bytes=new java.io.ByteArrayOutputStream();
    try{System.setOut(new java.io.PrintStream(bytes));var live=new LoopMetrics(true);live.armTick(System.nanoTime());live.runTick(()->{});live.finish();}finally{System.setOut(old);}
    var output=bytes.toString(java.nio.charset.StandardCharsets.UTF_8);
    if(!output.contains("LOOP_METRICS seq=1 ")||!output.contains("tick_count=1")||!output.contains("LOOP_METRICS_COMPLETE"))throw new AssertionError(output);
    System.out.println("PASS partial window is flushed at scheduler termination");
    System.out.println("PASS bounded timing aggregation, threshold, reset and disabled execution");
 }
}
