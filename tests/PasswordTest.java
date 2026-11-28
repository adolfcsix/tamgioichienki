public final class PasswordTest {
    private static void check(boolean ok) { if(!ok)throw new AssertionError(); }
    public static void main(String[] args) throws Exception {
        String p="Unique-Pass123!";
        String a=AccountStore.hash(p), b=AccountStore.hash(p);
        check(!a.equals(b));check(!a.contains(p));check(AccountStore.verify(p,a));check(AccountStore.verify(p,b));
        check(!AccountStore.verify(p+"!",a));check(!AccountStore.verify(p,"invalid"));check(!AccountStore.verify(p,a.replace("600000","1")));
        check(AccountStore.validPassword(p));check(!AccountStore.validPassword("short"));check(!AccountStore.validPassword("Pass|word123456"));
        check(AccountStore.validUsername("Player_01"));check(!AccountStore.validUsername("Player|01"));
        System.out.println("PASS PBKDF2 salt, password verification, malformed hash rejection, input validation");
    }
}
