import java.sql.*;
import java.util.concurrent.Executor;

/** A single owned DB session must never be silently reconnected or replayed. */
final class DbSafety {
    static final int QUERY_SECONDS=2, NETWORK_MS=3000, LOCK_MS=750;
    static final Executor DIRECT=Runnable::run;
    private volatile boolean fenced;
    boolean fenced(){return fenced;}
    void fence(){fenced=true;}
    void require() throws SQLException {if(fenced)throw new SQLException("Database session fenced; restart required","08006");}
    static final class VersionConflict extends SQLException {
        VersionConflict(){super("Character write conflict","40001");}
    }
    @FunctionalInterface interface Work<T>{T run() throws SQLException;}
    <T> T run(Work<T> work)throws SQLException{
        require();
        try{return work.run();}
        catch(SQLException e){if(!(e instanceof VersionConflict)||e.getSuppressed().length!=0)fence();throw e;}
        catch(RuntimeException e){fence();throw e;}
    }
    /** Never restore auto-commit after a failed rollback: that can commit partial work. */
    <T> T transaction(Connection db,Work<T> work)throws SQLException{
        require();
        try{
            if(!db.getAutoCommit())throw new SQLException("Unexpected nested transaction");
            db.setAutoCommit(false);
        }catch(SQLException|RuntimeException e){fence();throw e;}
        T result;
        try{result=work.run();}
        catch(SQLException|RuntimeException e){
            if(!(e instanceof VersionConflict)||e.getSuppressed().length!=0)fence();
            try{db.rollback();}catch(SQLException|RuntimeException rollback){fence();e.addSuppressed(rollback);throw e;}
            try{db.setAutoCommit(true);}catch(SQLException|RuntimeException reset){fence();e.addSuppressed(reset);}
            throw e;
        }
        try{db.commit();}
        catch(SQLException|RuntimeException e){
            // A failed COMMIT response is ambiguous; never replay or allow new writes.
            fence();
            try{db.rollback();}catch(SQLException|RuntimeException rollback){e.addSuppressed(rollback);}
            throw e;
        }
        try{db.setAutoCommit(true);}catch(SQLException|RuntimeException e){fence();throw e;}
        return result;
    }
    static PreparedStatement prepare(Connection db,String sql)throws SQLException{
        var st=db.prepareStatement(sql);
        try{st.setQueryTimeout(QUERY_SECONDS);return st;}
        catch(SQLException|RuntimeException e){try{st.close();}catch(SQLException close){e.addSuppressed(close);}throw e;}
    }
}
